namespace CodingApp.Models;

public sealed class UserSession
{
    public string Username { get; init; } = string.Empty;
    public string AccessToken { get; init; } = string.Empty;
    public bool IsAuthenticated => !string.IsNullOrWhiteSpace(AccessToken);
}
