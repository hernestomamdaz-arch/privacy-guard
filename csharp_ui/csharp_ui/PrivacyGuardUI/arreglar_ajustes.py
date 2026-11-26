files = {
"SettingsWindow.axaml.cs": """using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.Primitives;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media;
using Avalonia.Platform.Storage;
using System.Linq;
using System.Threading.Tasks;
using Avalonia.Threading;

namespace PrivacyGuardUI
{
    public partial class SettingsWindow : Window
    {
        public SettingsWindow()
        {
            InitializeComponent();
            
            // Usamos Dispatcher para asegurar que la ventana se ha dibujado antes de cargar los valores
            Dispatcher.UIThread.Post(() =>
            {
                SldOpacity.Value = ConfigManager.Current.Opacity;
                TxtBgPath.Text = string.IsNullOrEmpty(ConfigManager.Current.BgPath) ? "Ninguno seleccionado" : ConfigManager.Current.BgPath;
                
                if (ConfigManager.Current.Language == "en_us") CmbIdioma.SelectedIndex = 2;
                else if (ConfigManager.Current.Language == "pt_br") CmbIdioma.SelectedIndex = 4;
                else CmbIdioma.SelectedIndex = 0;
            });
        }

        private void Window_PointerPressed(object? sender, PointerPressedEventArgs e)
        {
            if (e.GetCurrentPoint(this).Properties.IsLeftButtonPressed) BeginMoveDrag(e);
        }

        private void CmbIdioma_SelectionChanged(object? sender, SelectionChangedEventArgs e)
        {
            // CORRECCIÓN: Usamos el sender en lugar de CmbIdioma para evitar NullReference
            if (sender is ComboBox cmb)
            {
                int idx = cmb.SelectedIndex;
                if (idx == 2) ConfigManager.Current.Language = "en_us";
                else if (idx == 4) ConfigManager.Current.Language = "pt_br";
                else ConfigManager.Current.Language = "es_latam";
                
                if (this.Owner is MainWindow main) main.ApplyLanguage();
            }
        }

        private void SldOpacity_ValueChanged(object? sender, RangeBaseValueChangedEventArgs e)
        {
            // CORRECCIÓN: Usamos el sender en lugar de SldOpacity
            if (sender is Slider slider && ConfigManager.Current != null)
            {
                ConfigManager.Current.Opacity = slider.Value;
                if (this.Owner != null) this.Owner.Opacity = slider.Value;
            }
        }

        private async void BtnSelectBg_Click(object? sender, RoutedEventArgs e)
        {
            var files = await StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
            {
                Title = "Selecciona una Imagen o GIF de fondo",
                AllowMultiple = false,
                FileTypeFilter = new[] { FilePickerFileTypes.ImageAll }
            });

            if (files.Any())
            {
                ConfigManager.Current.BgPath = files[0].Path.LocalPath;
                TxtBgPath.Text = ConfigManager.Current.BgPath;
            }
        }

        private void BtnRemoveBg_Click(object? sender, RoutedEventArgs e)
        {
            ConfigManager.Current.BgPath = "";
            TxtBgPath.Text = "Ninguno seleccionado";
        }

        private void BtnClose_Click(object? sender, RoutedEventArgs e)
        {
            ConfigManager.Save();
            this.Close();
        }
    }
}"""
}

for filename, content in files.items():
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
print("✅ Ventana de Ajustes corregida.")
