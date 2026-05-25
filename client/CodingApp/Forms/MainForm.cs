using CodingApp.Models;
using CodingApp.Services;

namespace CodingApp.Forms;

public partial class MainForm : Form
{
    private readonly UserSession _session;
    private readonly ApiService _api = new();

    public MainForm(UserSession session)
    {
        _session = session;
        _api.SetToken(session);
        InitializeComponent();
    }

    private void InitializeComponent()
    {
        Text = $"Кодирование — {_session.Username}";
        ClientSize = new Size(900, 600);
        StartPosition = FormStartPosition.CenterScreen;

        var lbl = new Label
        {
            Text = "Главная форма (Хаффман, Шеннон–Фано, Хэмминг) — шаг 2+",
            Location = new Point(24, 24),
            AutoSize = true,
            Font = new Font(Font.FontFamily, 11f),
        };
        Controls.Add(lbl);
    }
}
