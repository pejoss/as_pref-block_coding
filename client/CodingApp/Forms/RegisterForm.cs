using CodingApp.Models;
using CodingApp.Services;

namespace CodingApp.Forms;

public partial class RegisterForm : Form
{
    private TextBox _txtLogin = null!;
    private TextBox _txtPassword = null!;
    private TextBox _txtPasswordConfirm = null!;
    private Button _btnRegister = null!;

    public RegisterForm()
    {
        InitializeComponent();
    }

    private void InitializeComponent()
    {
        Text = "Регистрация";
        ClientSize = new Size(440, 300);
        StartPosition = FormStartPosition.CenterParent;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        MinimizeBox = false;

        var lblLogin = new Label { Text = "Логин:", Location = new Point(24, 24), AutoSize = true };
        _txtLogin = new TextBox { Location = new Point(24, 48), Width = 380 };

        var lblPass = new Label { Text = "Пароль:", Location = new Point(24, 88), AutoSize = true };
        _txtPassword = new TextBox
        {
            Location = new Point(24, 112),
            Width = 380,
            PasswordChar = '*',
        };

        var lblConfirm = new Label { Text = "Повтор пароля:", Location = new Point(24, 152), AutoSize = true };
        _txtPasswordConfirm = new TextBox
        {
            Location = new Point(24, 176),
            Width = 380,
            PasswordChar = '*',
        };

        _btnRegister = new Button
        {
            Text = "Зарегистрироваться",
            Location = new Point(24, 220),
            Width = 180,
            Height = 32,
        };
        var btnCancel = new Button { Text = "Отмена", Location = new Point(220, 220), Width = 100, Height = 32 };

        _btnRegister.Click += BtnRegister_Click;
        btnCancel.Click += (_, _) => Close();

        Controls.AddRange([
            lblLogin, _txtLogin, lblPass, _txtPassword,
            lblConfirm, _txtPasswordConfirm, _btnRegister, btnCancel,
        ]);
        AcceptButton = _btnRegister;
    }

    private async void BtnRegister_Click(object? sender, EventArgs e)
    {
        var login = _txtLogin.Text.Trim();
        var password = _txtPassword.Text;
        var confirm = _txtPasswordConfirm.Text;

        if (string.IsNullOrWhiteSpace(login) || string.IsNullOrWhiteSpace(password))
        {
            MessageBox.Show("Заполните логин и пароль.", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }

        if (password != confirm)
        {
            MessageBox.Show("Пароли не совпадают.", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }

        var api = new ApiService(UserSession.ServerUrl);
        _btnRegister.Enabled = false;
        try
        {
            var message = await api.RegisterAsync(login, password).ConfigureAwait(true);
            MessageBox.Show(message, "Регистрация", MessageBoxButtons.OK, MessageBoxIcon.Information);
            DialogResult = DialogResult.OK;
            Close();
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.Message, "Ошибка регистрации", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally
        {
            _btnRegister.Enabled = true;
        }
    }
}
