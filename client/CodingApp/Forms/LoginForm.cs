using CodingApp.Services;

namespace CodingApp.Forms;

public partial class LoginForm : Form
{
    private readonly ApiService _api = new();

    public LoginForm()
    {
        InitializeComponent();
    }

    private void InitializeComponent()
    {
        Text = "Вход";
        ClientSize = new Size(400, 220);
        StartPosition = FormStartPosition.CenterScreen;

        var lblUser = new Label { Text = "Логин:", Location = new Point(24, 24), AutoSize = true };
        var txtUser = new TextBox { Location = new Point(24, 48), Width = 340 };
        var lblPass = new Label { Text = "Пароль:", Location = new Point(24, 88), AutoSize = true };
        var txtPass = new TextBox { Location = new Point(24, 112), Width = 340, UseSystemPasswordChar = true };
        var btnLogin = new Button { Text = "Войти", Location = new Point(24, 156), Width = 100 };
        var btnRegister = new Button { Text = "Регистрация", Location = new Point(140, 156), Width = 120 };

        btnRegister.Click += (_, _) =>
        {
            Hide();
            using var reg = new RegisterForm();
            reg.ShowDialog();
            Show();
        };

        btnLogin.Click += async (_, _) =>
        {
            var session = await _api.LoginAsync(txtUser.Text, txtPass.Text);
            if (session is null)
            {
                MessageBox.Show("Ошибка входа", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            Hide();
            using var main = new MainForm(session);
            main.ShowDialog();
            Show();
        };

        Controls.AddRange([lblUser, txtUser, lblPass, txtPass, btnLogin, btnRegister]);
    }
}
