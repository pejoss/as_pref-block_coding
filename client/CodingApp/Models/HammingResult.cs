namespace CodingApp.Models;

public sealed class HammingResult
{
    public string Corrected { get; set; } = string.Empty;
    public string DataBits { get; set; } = string.Empty;
    public bool HadError { get; set; }
    public bool ErrorCorrected { get; set; }
    public int ErrorCount { get; set; }
    public int? ErrorPosition { get; set; }
}
