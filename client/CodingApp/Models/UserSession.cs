namespace CodingApp.Models;

/// <summary>Глобальная сессия пользователя.</summary>
public static class UserSession
{
    public static string Token { get; set; } = string.Empty;
    public static string ServerUrl { get; set; } = "https://localhost:8000";

    public static bool IsAuthenticated => !string.IsNullOrWhiteSpace(Token);
}
