using System.Text;
using System.Text.RegularExpressions;
using CodingApp.Models;
using CodingApp.Services;

namespace CodingApp.Forms;

public partial class MainForm : Form
{
    private static readonly Regex BinaryRegex = new(@"^[01]+$", RegexOptions.Compiled);

    private const int MinLength = 2;
    private const int MaxLength = 30_000;

    private readonly string _username;
    private readonly ApiService _api;
    private Dictionary<string, string> _huffmanTable = new();
    private Dictionary<string, string> _shannonTable = new();
    private int? _shannonBlockSize;
    private string? _loadedSourcePath;
    private string _loadedSourceText = string.Empty;
    private int _hammingDataLength;
    private string _hammingEncoded = string.Empty;

    private ComboBox _cmbAlgorithm = null!;
    private ComboBox _cmbMode = null!;
    private ComboBox _cmbShannonType = null!;
    private NumericUpDown _numBlockSize = null!;
    private Label _lblShannonType = null!;
    private Label _lblBlockSize = null!;
    private TextBox _txtInput = null!;
    private TextBox _txtResult = null!;
    private Label _lblStats = null!;
    private Label _lblSourceFile = null!;
    private Button _btnLoadFile = null!;
    private Button _btnSend = null!;
    private Button _btnClear = null!;
    private Button _btnExit = null!;

    public MainForm(string username)
    {
        _username = username;
        _api = new ApiService(UserSession.ServerUrl);
        InitializeComponent();
        UpdateUiForSelection();
    }

    private void InitializeComponent()
    {
        Text = $"Кодирование — {_username}";
        ClientSize = new Size(920, 680);
        StartPosition = FormStartPosition.CenterScreen;

        var lblAlgo = new Label { Text = "Алгоритм:", Location = new Point(24, 20), AutoSize = true };
        _cmbAlgorithm = new ComboBox
        {
            Location = new Point(120, 16),
            Width = 200,
            DropDownStyle = ComboBoxStyle.DropDownList,
        };
        _cmbAlgorithm.Items.AddRange(["Хаффман", "Шеннон-Фано", "Хэмминг"]);
        _cmbAlgorithm.SelectedIndex = 0;
        _cmbAlgorithm.SelectedIndexChanged += (_, _) =>
        {
            if (IsHamming && !IsEncodeMode && string.IsNullOrEmpty(_hammingEncoded))
            {
                MessageBox.Show(
                    "Сначала выполните кодирование Хэмминга.",
                    "Ошибка",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                _cmbMode.SelectedIndex = 0;
            }
            UpdateUiForSelection();
        };

        var lblMode = new Label { Text = "Режим:", Location = new Point(340, 20), AutoSize = true };
        _cmbMode = new ComboBox
        {
            Location = new Point(410, 16),
            Width = 180,
            DropDownStyle = ComboBoxStyle.DropDownList,
        };
        _cmbMode.Items.AddRange(["Кодирование", "Декодирование"]);
        _cmbMode.SelectedIndex = 0;
        _cmbMode.SelectedIndexChanged += CmbMode_SelectedIndexChanged;

        _lblShannonType = new Label { Text = "Тип:", Location = new Point(610, 20), AutoSize = true, Visible = false };
        _cmbShannonType = new ComboBox
        {
            Location = new Point(650, 16),
            Width = 130,
            DropDownStyle = ComboBoxStyle.DropDownList,
            Visible = false,
        };
        _cmbShannonType.Items.AddRange(["Посимвольное", "Блочное"]);
        _cmbShannonType.SelectedIndex = 0;
        _cmbShannonType.SelectedIndexChanged += (_, _) => UpdateUiForSelection();

        _lblBlockSize = new Label { Text = "Блок:", Location = new Point(790, 20), AutoSize = true, Visible = false };
        _numBlockSize = new NumericUpDown
        {
            Location = new Point(840, 16),
            Width = 56,
            Minimum = 2,
            Maximum = 100,
            Value = 2,
            Visible = false,
        };

        _btnLoadFile = new Button
        {
            Text = "Загрузить файл",
            Location = new Point(24, 52),
            Width = 160,
            Height = 32,
        };
        _btnLoadFile.Click += BtnLoadFile_Click;

        _lblSourceFile = new Label
        {
            Text = "Файл не выбран",
            Location = new Point(200, 58),
            Size = new Size(684, 24),
        };

        var lblInput = new Label { Text = "Входные данные:", Location = new Point(24, 92), AutoSize = true };
        _txtInput = new TextBox
        {
            Location = new Point(24, 116),
            Size = new Size(860, 180),
            Multiline = true,
            ScrollBars = ScrollBars.Vertical,
            Font = new Font("Consolas", 10f),
        };

        _btnSend = new Button { Text = "Выполнить", Location = new Point(24, 308), Width = 140, Height = 36 };
        _btnClear = new Button { Text = "Очистить", Location = new Point(180, 308), Width = 120, Height = 36 };
        _btnExit = new Button { Text = "Выйти", Location = new Point(780, 308), Width = 100, Height = 36 };

        var lblResult = new Label { Text = "Результат:", Location = new Point(24, 360), AutoSize = true };
        _txtResult = new TextBox
        {
            Location = new Point(24, 384),
            Size = new Size(860, 200),
            Multiline = true,
            ReadOnly = true,
            ScrollBars = ScrollBars.Vertical,
            Font = new Font("Consolas", 10f),
            BackColor = SystemColors.Control,
        };

        _lblStats = new Label
        {
            Text = "Статистика: —",
            Location = new Point(24, 596),
            Size = new Size(860, 56),
            AutoSize = false,
        };

        _btnSend.Click += BtnSend_Click;
        _btnClear.Click += (_, _) => ClearAll();
        _btnExit.Click += (_, _) =>
        {
            UserSession.Token = string.Empty;
            Close();
        };

        Controls.AddRange([
            lblAlgo, _cmbAlgorithm, lblMode, _cmbMode,
            _lblShannonType, _cmbShannonType, _lblBlockSize, _numBlockSize,
            _btnLoadFile, _lblSourceFile,
            lblInput, _txtInput, _btnSend, _btnClear, _btnExit,
            lblResult, _txtResult, _lblStats,
        ]);
    }

    private bool IsPrefixAlgorithm =>
        _cmbAlgorithm.SelectedItem?.ToString() is "Хаффман" or "Шеннон-Фано";

    private bool IsEncodeMode => _cmbMode.SelectedIndex == 0;

    private bool IsHamming => _cmbAlgorithm.SelectedItem?.ToString() == "Хэмминг";

    private bool IsShannonBlockEncode =>
        IsShannon && IsEncodeMode && _cmbShannonType.SelectedIndex == 1;

    private bool IsShannon =>
        _cmbAlgorithm.SelectedItem?.ToString() == "Шеннон-Фано";

    private void CmbMode_SelectedIndexChanged(object? sender, EventArgs e)
    {
        if (IsHamming && !IsEncodeMode && string.IsNullOrEmpty(_hammingEncoded))
        {
            MessageBox.Show(
                "Сначала выполните кодирование Хэмминга. Декодирование доступно только после кодирования в текущем сеансе.",
                "Ошибка",
                MessageBoxButtons.OK,
                MessageBoxIcon.Warning);
            _cmbMode.SelectedIndex = 0;
            return;
        }

        if (IsHamming && !IsEncodeMode && !string.IsNullOrEmpty(_hammingEncoded))
            _txtInput.Text = _txtResult.Text;

        UpdateUiForSelection();
    }

    private void UpdateUiForSelection()
    {
        var isHamming = IsHamming;
        var prefixEncode = IsPrefixAlgorithm && IsEncodeMode;

        _btnLoadFile.Visible = prefixEncode || (!IsEncodeMode && IsPrefixAlgorithm);
        _btnLoadFile.Enabled = prefixEncode || (!IsEncodeMode && IsPrefixAlgorithm);
        _lblSourceFile.Visible = prefixEncode || (!IsEncodeMode && IsPrefixAlgorithm);

        _txtInput.ReadOnly = prefixEncode;
        _txtInput.BackColor = prefixEncode ? SystemColors.Control : SystemColors.Window;

        var showShannonOptions = IsShannon && IsEncodeMode;
        _lblShannonType.Visible = showShannonOptions;
        _cmbShannonType.Visible = showShannonOptions;
        var showBlockSize = showShannonOptions && _cmbShannonType.SelectedIndex == 1;
        _lblBlockSize.Visible = showBlockSize;
        _numBlockSize.Visible = showBlockSize;

        if (prefixEncode)
        {
            _txtInput.Clear();
            _txtInput.PlaceholderText = "Текст загружается из файла (.txt, UTF-8)";
        }
        else if (isHamming)
        {
            _txtInput.PlaceholderText = IsEncodeMode
                ? "Введите исходную битовую строку (0 и 1)"
                : "Измените 1 или 2 бита в закодированном слове перед декодированием";
        }
        else if (!IsEncodeMode)
        {
            _txtInput.PlaceholderText = "Загрузите файл с закодированной строкой или введите биты вручную";
        }
        else
        {
            _txtInput.PlaceholderText = string.Empty;
        }

        if (!prefixEncode && !( !IsEncodeMode && IsPrefixAlgorithm))
        {
            _loadedSourcePath = null;
            _loadedSourceText = string.Empty;
            _lblSourceFile.Text = "Файл не выбран";
        }
    }

    private void ClearAll()
    {
        _txtInput.Clear();
        _txtResult.Clear();
        _lblStats.Text = "Статистика: —";
        _loadedSourcePath = null;
        _loadedSourceText = string.Empty;
        _lblSourceFile.Text = "Файл не выбран";
        _hammingDataLength = 0;
        _hammingEncoded = string.Empty;
        _shannonBlockSize = null;
        if (_cmbMode.SelectedIndex != 0)
            _cmbMode.SelectedIndex = 0;
    }

    private void BtnLoadFile_Click(object? sender, EventArgs e)
    {
        using var dialog = new OpenFileDialog
        {
            Title = IsEncodeMode ? "Выберите текстовый файл для кодирования" : "Выберите файл с закодированной строкой",
            Filter = "Текстовые файлы (*.txt)|*.txt|Все файлы (*.*)|*.*",
        };

        if (dialog.ShowDialog() != DialogResult.OK)
            return;

        try
        {
            var content = File.ReadAllText(dialog.FileName, Encoding.UTF8);
            _loadedSourcePath = dialog.FileName;
            _loadedSourceText = content;

            if (IsPrefixAlgorithm && IsEncodeMode)
            {
                _lblSourceFile.Text = $"Выбран файл: {Path.GetFileName(dialog.FileName)}";
                _txtInput.Text = $"Загружен файл: {Path.GetFileName(dialog.FileName)} ({content.Length} символов в файле)";
            }
            else
            {
                _txtInput.Text = content.Trim();
                _lblSourceFile.Text = $"Выбран файл: {Path.GetFileName(dialog.FileName)}";
            }
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Не удалось прочитать файл: {ex.Message}", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private async void BtnSend_Click(object? sender, EventArgs e)
    {
        var algorithm = _cmbAlgorithm.SelectedItem?.ToString() ?? "Хаффман";
        var encodeMode = IsEncodeMode;
        var input = GetEffectiveInput(algorithm, encodeMode);

        if (!ValidateInput(input, algorithm, encodeMode, out var error))
        {
            MessageBox.Show(error, "Ошибка валидации", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }

        _btnSend.Enabled = false;
        try
        {
            if (encodeMode)
                await ExecuteEncodeAsync(algorithm, input).ConfigureAwait(true);
            else
                await ExecuteDecodeAsync(algorithm, input.Trim()).ConfigureAwait(true);
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.Message, "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally
        {
            _btnSend.Enabled = true;
        }
    }

    private string GetEffectiveInput(string algorithm, bool encodeMode)
    {
        if (IsPrefixAlgorithm && encodeMode)
            return _loadedSourceText;

        return _txtInput.Text;
    }

    private bool ValidateInput(string input, string algorithm, bool encodeMode, out string error)
    {
        error = string.Empty;

        if (algorithm is "Хаффман" or "Шеннон-Фано" && encodeMode)
        {
            if (string.IsNullOrEmpty(_loadedSourcePath) || string.IsNullOrEmpty(_loadedSourceText))
            {
                error = "Выберите текстовый файл для кодирования.";
                return false;
            }

            if (_loadedSourceText.Length > MaxLength)
            {
                error = $"Размер файла не должен превышать {MaxLength} символов.";
                return false;
            }

            if (algorithm == "Шеннон-Фано" && IsShannonBlockEncode
                && _loadedSourceText.Length < (int)_numBlockSize.Value)
            {
                error =
                    $"Размер блока ({_numBlockSize.Value}) не может превышать длину текста ({_loadedSourceText.Length}).";
                return false;
            }

            return true;
        }

        if (algorithm == "Хэмминг" && !encodeMode)
        {
            if (string.IsNullOrEmpty(_hammingEncoded))
            {
                error = "Сначала выполните кодирование Хэмминга.";
                return false;
            }
        }

        if (string.IsNullOrEmpty(input))
        {
            error = "Введите данные в поле «Входные данные».";
            return false;
        }

        if (algorithm == "Хэмминг")
        {
            var bits = input.Trim();
            if (!BinaryRegex.IsMatch(bits))
            {
                error = "Для Хэмминга допустимы только символы 0 и 1.";
                return false;
            }

            if (!encodeMode && bits.Length != _hammingEncoded.Length)
            {
                error =
                    $"Длина закодированного слова должна быть {_hammingEncoded.Length} бит " +
                    $"(как после кодирования). Сейчас введено {bits.Length} бит.";
                return false;
            }

            return true;
        }

        if (!encodeMode)
        {
            if (!BinaryRegex.IsMatch(input.Trim()))
            {
                error = "Для декодирования введите битовую строку (0 и 1) или загрузите файл.";
                return false;
            }
            return true;
        }

        return true;
    }

    private async Task ExecuteEncodeAsync(string algorithm, string input)
    {
        switch (algorithm)
        {
            case "Хаффман":
            {
                var result = await _api.EncodeHuffmanAsync(input).ConfigureAwait(true);
                _huffmanTable = result.Table;
                _txtResult.Text = result.Encoded;
                SavePrefixEncodeOutputs(result, "huffman");
                break;
            }
            case "Шеннон-Фано":
            {
                int? blockSize = IsShannonBlockEncode ? (int)_numBlockSize.Value : null;
                var result = await _api.EncodeShannonFanoAsync(input, blockSize).ConfigureAwait(true);
                _shannonTable = result.Table;
                _shannonBlockSize = blockSize;
                _txtResult.Text = result.Encoded;
                SavePrefixEncodeOutputs(result, "shannon");
                break;
            }
            case "Хэмминг":
            {
                var bits = input.Trim();
                var encoded = await _api.EncodeHammingAsync(bits).ConfigureAwait(true);
                _hammingDataLength = bits.Length;
                _hammingEncoded = encoded;
                _txtResult.Text = encoded;
                _lblStats.Text =
                    $"Статистика: исходных бит — {bits.Length}, закодированных — {encoded.Length}. " +
                    "Переключитесь на декодирование, при необходимости измените биты во «Входных данных».";
                break;
            }
        }
    }

    private void SavePrefixEncodeOutputs(EncodeResult result, string prefix)
    {
        var baseName = string.IsNullOrWhiteSpace(_loadedSourcePath)
            ? prefix
            : Path.GetFileNameWithoutExtension(_loadedSourcePath);

        using var encodedDialog = new SaveFileDialog
        {
            Title = "Сохранить закодированный текст",
            Filter = "Текстовые файлы (*.txt)|*.txt",
            FileName = $"{baseName}_encoded.txt",
        };

        if (encodedDialog.ShowDialog() != DialogResult.OK)
        {
            _lblStats.Text = "Кодирование выполнено. Сохранение файлов отменено пользователем.";
            return;
        }

        var encodedPath = encodedDialog.FileName;
        File.WriteAllText(encodedPath, result.Encoded, Encoding.UTF8);

        using var reportDialog = new SaveFileDialog
        {
            Title = "Сохранить статистический отчёт",
            Filter = "Текстовые файлы (*.txt)|*.txt",
            FileName = $"{baseName}_statistics.txt",
        };

        string? reportPath = null;
        if (reportDialog.ShowDialog() == DialogResult.OK)
        {
            reportPath = reportDialog.FileName;
            File.WriteAllText(reportPath, result.Report, Encoding.UTF8);
        }

        _lblStats.Text =
            $"Статистика: исходных бит — {result.Stats.OriginalBits}, " +
            $"закодированных — {result.Stats.EncodedBits}, " +
            $"коэффициент сжатия — {result.Stats.CompressionRatio:F4}. " +
            $"Файлы: {Path.GetFileName(encodedPath)}" +
            (reportPath != null ? $", {Path.GetFileName(reportPath)}" : string.Empty);
    }

    private async Task ExecuteDecodeAsync(string algorithm, string input)
    {
        switch (algorithm)
        {
            case "Хаффман":
            {
                if (_huffmanTable.Count == 0)
                {
                    MessageBox.Show(
                        "Сначала выполните кодирование методом Хаффмана в текущем сеансе.",
                        "Нет таблицы кодов",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Warning);
                    return;
                }
                var text = await _api.DecodeHuffmanAsync(input, _huffmanTable).ConfigureAwait(true);
                _txtResult.Text = text;
                _lblStats.Text = "Статистика: декодирование методом Хаффмана выполнено успешно.";
                break;
            }
            case "Шеннон-Фано":
            {
                if (_shannonTable.Count == 0)
                {
                    MessageBox.Show(
                        "Сначала выполните кодирование методом Шеннона–Фано в текущем сеансе.",
                        "Нет таблицы кодов",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Warning);
                    return;
                }
                var text = await _api.DecodeShannonFanoAsync(input, _shannonTable, _shannonBlockSize)
                    .ConfigureAwait(true);
                _txtResult.Text = text;
                _lblStats.Text = _shannonBlockSize is > 1
                    ? $"Статистика: блочное декодирование Шеннона–Фано (k={_shannonBlockSize}) выполнено успешно."
                    : "Статистика: декодирование методом Шеннона–Фано выполнено успешно.";
                break;
            }
            case "Хэмминг":
            {
                var dataLen = _hammingDataLength > 0 ? _hammingDataLength : (int?)null;
                var result = await _api.DecodeHammingAsync(input, dataLen).ConfigureAwait(true);

                switch (result.ErrorCount)
                {
                    case 0:
                        _txtResult.Text = result.DataBits;
                        _lblStats.Text = "Статистика: ошибок не обнаружено.";
                        MessageBox.Show(
                            "Ошибок в переданном слове не обнаружено.",
                            "Декодирование Хэмминга",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Information);
                        break;
                    case 1:
                        _txtResult.Text = result.DataBits;
                        _lblStats.Text =
                            $"Статистика: обнаружена и исправлена ошибка (позиция {result.ErrorPosition}).";
                        MessageBox.Show(
                            $"Обнаружена и исправлена ошибка в позиции {result.ErrorPosition}.\n" +
                            $"Восстановленные данные: {result.DataBits}",
                            "Декодирование Хэмминга",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Information);
                        break;
                    default:
                        _txtResult.Text = string.Empty;
                        _lblStats.Text = "Статистика: обнаружены 2 неправильных бита. Исправление невозможно.";
                        MessageBox.Show(
                            "Обнаружена ошибка: 2 неправильных бита. Код Хэмминга исправляет только одну ошибку.",
                            "Декодирование Хэмминга",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Warning);
                        break;
                }
                break;
            }
        }
    }
}
