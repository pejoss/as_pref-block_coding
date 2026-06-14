using CodingApp.Models;
using CodingApp.Services;

namespace CodingApp.Forms;

public partial class LoginForm : Form
{
    private TextBox _txtServer = null!;
    private TextBox _txtLogin = null!;
    private TextBox _txtPassword = null!;
    private Button _btnLogin = null!;
    private LinkLabel _lnkRegister = null!;

    public LoginForm()
    {
        InitializeComponent();
    }

    private void InitializeComponent()
    {
        Text = "Вход";
        ClientSize = new Size(440, 280);
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;

        var lblServer = new Label { Text = "Адрес сервера:", Location = new Point(24, 20), AutoSize = true };
        _txtServer = new TextBox
        {
            Location = new Point(24, 44),
            Width = 380,
            Text = UserSession.ServerUrl,
        };

        var lblLogin = new Label { Text = "Логин:", Location = new Point(24, 80), AutoSize = true };
        _txtLogin = new TextBox { Location = new Point(24, 104), Width = 380 };

        var lblPass = new Label { Text = "Пароль:", Location = new Point(24, 140), AutoSize = true };
        _txtPassword = new TextBox
        {
            Location = new Point(24, 164),
            Width = 380,
            PasswordChar = '*',
        };

        _btnLogin = new Button { Text = "Войти", Location = new Point(24, 208), Width = 120, Height = 32 };
        _lnkRegister = new LinkLabel
        {
            Text = "Регистрация",
            Location = new Point(160, 214),
            AutoSize = true,
        };

        _btnLogin.Click += BtnLogin_Click;
        _lnkRegister.LinkClicked += LnkRegister_LinkClicked;

        Controls.AddRange([lblServer, _txtServer, lblLogin, _txtLogin, lblPass, _txtPassword, _btnLogin, _lnkRegister]);
        AcceptButton = _btnLogin;
    }

    private async void BtnLogin_Click(object? sender, EventArgs e)
    {
        var serverUrl = _txtServer.Text.Trim();
        var login = _txtLogin.Text.Trim();
        var password = _txtPassword.Text;

        if (string.IsNullOrWhiteSpace(serverUrl) || string.IsNullOrWhiteSpace(login) || string.IsNullOrWhiteSpace(password))
        {
            MessageBox.Show("Заполните адрес сервера, логин и пароль.", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }

        UserSession.ServerUrl = serverUrl.TrimEnd('/');
        var api = new ApiService(UserSession.ServerUrl);

        _btnLogin.Enabled = false;
        _lnkRegister.Enabled = false;
        try
        {
            await api.LoginAsync(login, password).ConfigureAwait(true);
            Hide();
            using var main = new MainForm(login);
            main.ShowDialog();
            Show();
            _txtPassword.Clear();
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.Message, "Ошибка входа", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally
        {
            _btnLogin.Enabled = true;
            _lnkRegister.Enabled = true;
        }
    }

    private void LnkRegister_LinkClicked(object? sender, LinkLabelLinkClickedEventArgs e)
    {
        if (string.IsNullOrWhiteSpace(_txtServer.Text))
        {
            MessageBox.Show("Укажите адрес сервера.", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }

        UserSession.ServerUrl = _txtServer.Text.Trim().TrimEnd('/');
        Hide();
        using var reg = new RegisterForm();
        reg.ShowDialog();
        Show();
    }
}
