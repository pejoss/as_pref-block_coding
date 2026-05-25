using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using CodingApp.Models;

namespace CodingApp.Services;

public sealed class ApiService
{
    private readonly HttpClient _http = new();
    private readonly string _baseUrl;

    public ApiService(string baseUrl = "http://127.0.0.1:8000")
    {
        _baseUrl = baseUrl.TrimEnd('/');
    }

    public void SetToken(UserSession session)
    {
        _http.DefaultRequestHeaders.Authorization = session.IsAuthenticated
            ? new AuthenticationHeaderValue("Bearer", session.AccessToken)
            : null;
    }

    public async Task<bool> HealthAsync(CancellationToken ct = default)
    {
        var response = await _http.GetAsync($"{_baseUrl}/health", ct);
        return response.IsSuccessStatusCode;
    }

    public async Task<UserSession?> LoginAsync(string username, string password, CancellationToken ct = default)
    {
        var payload = JsonSerializer.Serialize(new { username, password });
        using var content = new StringContent(payload, Encoding.UTF8, "application/json");
        var response = await _http.PostAsync($"{_baseUrl}/api/v1/auth/login", content, ct);
        if (!response.IsSuccessStatusCode)
            return null;

        // Заглушка до реализации auth на сервере
        return new UserSession { Username = username, AccessToken = "stub-token" };
    }
}
