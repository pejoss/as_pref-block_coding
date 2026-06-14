namespace CodingApp.Models;

public sealed class EncodeResult
{
    public string Encoded { get; set; } = string.Empty;
    public Dictionary<string, string> Table { get; set; } = new();
    public string Report { get; set; } = string.Empty;
    public EncodingStats Stats { get; set; } = new();
}

public sealed class EncodingStats
{
    public int OriginalBits { get; set; }
    public int EncodedBits { get; set; }
    public double CompressionRatio { get; set; }
}
