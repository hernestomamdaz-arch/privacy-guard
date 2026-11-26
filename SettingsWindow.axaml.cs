using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media;
using System.Threading.Tasks;

namespace PrivacyGuardUI
{
    public partial class SettingsWindow : Window
    {
        public SettingsWindow()
        {
            InitializeComponent();
        }

        private void Window_PointerPressed(object? sender, PointerPressedEventArgs e)
        {
            if (e.GetCurrentPoint(this).Properties.IsLeftButtonPressed) BeginMoveDrag(e);
        }

        private async void BtnSelectBg_Click(object? sender, RoutedEventArgs e)
        {
            // En C#, llamar al selector de archivos nativo es asíncrono
            var dialog = new OpenFileDialog();
            dialog.Filters.Add(new FileDialogFilter() { Name = "Imágenes", Extensions = { "png", "jpg", "jpeg", "gif" } });
            dialog.Title = "Selecciona una Imagen o GIF de fondo";

            var result = await dialog.ShowAsync(this);
            if (result != null && result.Length > 0)
            {
                TxtBgPath.Text = result[0]; // Aquí guardamos la ruta
            }
        }

        private void BtnRemoveBg_Click(object? sender, RoutedEventArgs e)
        {
            TxtBgPath.Text = "Ninguno seleccionado";
        }

        private void BtnClose_Click(object? sender, RoutedEventArgs e)
        {
            // Aplicar la opacidad a la ventana principal antes de cerrar (ejemplo)
            if (this.Owner != null)
            {
                this.Owner.Opacity = SldOpacity.Value;
            }
            this.Close();
        }
    }
}
