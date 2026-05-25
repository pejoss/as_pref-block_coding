namespace CodingApp.Forms;

public partial class RegisterForm : Form
{
    public RegisterForm()
    {
        InitializeComponent();
    }

    private void InitializeComponent()
    {
        Text = "Регистрация";
        ClientSize = new Size(400, 240);
        StartPosition = FormStartPosition.CenterParent;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        MinimizeBox = false;

        var lblUser = new Label { Text = "Логин:", Location = new Point(24, 24), AutoSize = true };
        var txtUser = new TextBox { Location = new Point(24, 48), Width = 340 };
        var lblPass = new Label { Text = "Пароль:", Location = new Point(24, 88), AutoSize = true };
        var txtPass = new TextBox { Location = new Point(24, 112), Width = 340, UseSystemPasswordChar = true };
        var btnOk = new Button { Text = "Создать", Location = new Point(24, 160), Width = 100 };
        var btnCancel = new Button { Text = "Отмена", Location = new Point(140, 160), Width = 100 };

        btnOk.Click += (_, _) =>
        {
            MessageBox.Show("Регистрация будет реализована на следующих шагах.", "Информация");
            DialogResult = DialogResult.OK;
            Close();
        };
        btnCancel.Click += (_, _) => Close();

        Controls.AddRange([lblUser, txtUser, lblPass, txtPass, btnOk, btnCancel]);
    }
}
