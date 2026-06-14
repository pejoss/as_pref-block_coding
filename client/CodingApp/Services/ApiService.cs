using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using CodingApp.Models;

namespace CodingApp.Services;

public sealed class ApiService
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNameCaseInsensitive = true,
    };

    private readonly HttpClient _http;

    public string BaseUrl { get; set; }

    public ApiService(string? baseUrl = null)
    {
        var handler = new HttpClientHandler
        {
            ServerCertificateCustomValidationCallback = static (_, _, _, _) => true,
        };
        _http = new HttpClient(handler);
        BaseUrl = (baseUrl ?? UserSession.ServerUrl).TrimEnd('/');
    }

    private string Url(string path) => $"{BaseUrl}{path}";

    private void ApplyAuthHeader()
    {
        _http.DefaultRequestHeaders.Authorization = UserSession.IsAuthenticated
            ? new AuthenticationHeaderValue("Bearer", UserSession.Token)
            : null;
    }

    public async Task<string> RegisterAsync(string login, string password, CancellationToken ct = default)
    {
        var payload = JsonSerializer.Serialize(new { login, password });
        using var content = new StringContent(payload, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync(Url("/auth/register"), content, ct).ConfigureAwait(false);
        await EnsureSuccessAsync(response).ConfigureAwait(false);

        var doc = await JsonDocument.ParseAsync(await response.Content.ReadAsStreamAsync(ct), cancellationToken: ct)
            .ConfigureAwait(false);
        return doc.RootElement.TryGetProperty("message", out var msg)
            ? msg.GetString() ?? "регистрация успешна"
            : "регистрация успешна";
    }

    public async Task<string> LoginAsync(string login, string password, CancellationToken ct = default)
    {
        ApplyAuthHeader();
        var payload = JsonSerializer.Serialize(new { login, password });
        using var content = new StringContent(payload, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync(Url("/auth/login"), content, ct).ConfigureAwait(false);
        await EnsureSuccessAsync(response).ConfigureAwait(false);

        var doc = await JsonDocument.ParseAsync(await response.Content.ReadAsStreamAsync(ct), cancellationToken: ct)
            .ConfigureAwait(false);
        if (!doc.RootElement.TryGetProperty("token", out var tokenEl))
            throw new Exception("Сервер не вернул токен авторизации");

        var token = tokenEl.GetString() ?? throw new Exception("Пустой токен авторизации");
        UserSession.Token = token;
        return token;
    }

    public async Task<EncodeResult> EncodeHuffmanAsync(string text, CancellationToken ct = default)
    {
        ApplyAuthHeader();
        return await PostEncodeAsync("/encode/huffman", new { text }, ct).ConfigureAwait(false);
    }

    public async Task<EncodeResult> EncodeShannonFanoAsync(
        string text,
        int? blockSize = null,
        CancellationToken ct = default)
    {
        ApplyAuthHeader();
        object payload = blockSize is >= 2
            ? new { text, block_size = blockSize }
            : new { text };
        return await PostEncodeAsync("/encode/shannon", payload, ct).ConfigureAwait(false);
    }

    public async Task<string> EncodeHammingAsync(string bits, CancellationToken ct = default)
    {
        ApplyAuthHeader();
        var payload = JsonSerializer.Serialize(new { bits });
        using var content = new StringContent(payload, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync(Url("/encode/hamming"), content, ct).ConfigureAwait(false);
        await EnsureSuccessAsync(response).ConfigureAwait(false);

        var doc = await JsonDocument.ParseAsync(await response.Content.ReadAsStreamAsync(ct), cancellationToken: ct)
            .ConfigureAwait(false);
        return doc.RootElement.GetProperty("encoded").GetString()
               ?? throw new Exception("Пустой ответ кодирования");
    }

    public async Task<string> DecodeHuffmanAsync(string encoded, Dictionary<string, string> table, CancellationToken ct = default)
    {
        ApplyAuthHeader();
        return await PostDecodeTextAsync("/decode/huffman", encoded, table, null, ct).ConfigureAwait(false);
    }

    public async Task<string> DecodeShannonFanoAsync(
        string encoded,
        Dictionary<string, string> table,
        int? blockSize = null,
        CancellationToken ct = default)
    {
        ApplyAuthHeader();
        return await PostDecodeTextAsync("/decode/shannon", encoded, table, blockSize, ct)
            .ConfigureAwait(false);
    }

    public async Task<HammingResult> DecodeHammingAsync(
        string encoded,
        int? dataLen = null,
        CancellationToken ct = default)
    {
        ApplyAuthHeader();
        var payload = JsonSerializer.Serialize(new { encoded, data_len = dataLen });
        using var content = new StringContent(payload, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync(Url("/decode/hamming"), content, ct).ConfigureAwait(false);
        await EnsureSuccessAsync(response).ConfigureAwait(false);

        var json = await response.Content.ReadAsStringAsync(ct).ConfigureAwait(false);
        using var doc = JsonDocument.Parse(json);
        var root = doc.RootElement;

        return new HammingResult
        {
            Corrected = root.TryGetProperty("corrected", out var correctedEl)
                ? correctedEl.GetString() ?? string.Empty
                : string.Empty,
            DataBits = root.TryGetProperty("data_bits", out var dataBitsEl)
                ? dataBitsEl.GetString() ?? string.Empty
                : string.Empty,
            HadError = root.TryGetProperty("had_error", out var hadErrorEl) && hadErrorEl.GetBoolean(),
            ErrorCorrected = root.TryGetProperty("error_corrected", out var correctedFlagEl)
                && correctedFlagEl.GetBoolean(),
            ErrorCount = root.TryGetProperty("error_count", out var errorCountEl)
                ? errorCountEl.GetInt32()
                : 0,
            ErrorPosition = root.TryGetProperty("error_position", out var positionEl)
                && positionEl.ValueKind != JsonValueKind.Null
                ? positionEl.GetInt32()
                : null,
        };
    }

    private async Task<EncodeResult> PostEncodeAsync(string path, object payload, CancellationToken ct)
    {
        var json = JsonSerializer.Serialize(payload);
        using var content = new StringContent(json, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync(Url(path), content, ct).ConfigureAwait(false);
        await EnsureSuccessAsync(response).ConfigureAwait(false);

        var responseJson = await response.Content.ReadAsStringAsync(ct).ConfigureAwait(false);
        using var doc = JsonDocument.Parse(responseJson);
        var root = doc.RootElement;

        var result = new EncodeResult
        {
            Encoded = root.GetProperty("encoded").GetString() ?? string.Empty,
        };

        if (root.TryGetProperty("table", out var tableEl))
        {
            foreach (var prop in tableEl.EnumerateObject())
                result.Table[prop.Name] = prop.Value.GetString() ?? string.Empty;
        }

        if (root.TryGetProperty("stats", out var statsEl))
        {
            result.Stats = new EncodingStats
            {
                OriginalBits = statsEl.TryGetProperty("original_bits", out var ob) ? ob.GetInt32() : 0,
                EncodedBits = statsEl.TryGetProperty("encoded_bits", out var eb) ? eb.GetInt32() : 0,
                CompressionRatio = statsEl.TryGetProperty("compression_ratio", out var cr) ? cr.GetDouble() : 0,
            };
        }

        if (root.TryGetProperty("report", out var reportEl))
            result.Report = reportEl.GetString() ?? string.Empty;

        return result;
    }

    private async Task<string> PostDecodeTextAsync(
        string path,
        string encoded,
        Dictionary<string, string> table,
        int? blockSize,
        CancellationToken ct)
    {
        object payload = blockSize is >= 2
            ? new { encoded, table, block_size = blockSize }
            : new { encoded, table };
        var json = JsonSerializer.Serialize(payload);
        using var content = new StringContent(json, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync(Url(path), content, ct).ConfigureAwait(false);
        await EnsureSuccessAsync(response).ConfigureAwait(false);

        var doc = await JsonDocument.ParseAsync(await response.Content.ReadAsStreamAsync(ct), cancellationToken: ct)
            .ConfigureAwait(false);
        return doc.RootElement.GetProperty("text").GetString()
               ?? throw new Exception("Пустой результат декодирования");
    }

    private static async Task EnsureSuccessAsync(HttpResponseMessage response)
    {
        if (response.IsSuccessStatusCode)
            return;

        var body = await response.Content.ReadAsStringAsync().ConfigureAwait(false);
        throw new Exception(ExtractErrorMessage(body, response.StatusCode));
    }

    private static string ExtractErrorMessage(string body, System.Net.HttpStatusCode statusCode)
    {
        try
        {
            using var doc = JsonDocument.Parse(body);
            if (doc.RootElement.TryGetProperty("detail", out var detail))
            {
                return detail.ValueKind switch
                {
                    JsonValueKind.String => detail.GetString() ?? body,
                    JsonValueKind.Array => string.Join("; ", detail.EnumerateArray().Select(GetValidationMessage)),
                    _ => detail.ToString(),
                };
            }
        }
        catch (JsonException)
        {
            // ignore
        }

        return string.IsNullOrWhiteSpace(body)
            ? $"Ошибка HTTP {(int)statusCode}"
            : body;
    }

    private static string GetValidationMessage(JsonElement item)
    {
        if (item.TryGetProperty("msg", out var msg))
            return msg.GetString() ?? item.ToString();
        return item.ToString();
    }
}
