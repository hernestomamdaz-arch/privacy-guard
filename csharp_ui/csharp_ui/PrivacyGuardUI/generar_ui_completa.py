files = {
"ConfigManager.cs": """using System;
using System.IO;
using System.Text.Json;

namespace PrivacyGuardUI
{
    public class UserConfig
    {
        public string Language { get; set; } = "es_latam";
        public double Opacity { get; set; } = 1.0;
        public string BgPath { get; set; } = "";
        public string PrimaryColor { get; set; } = "#9D4EDD";
    }

    public static class ConfigManager
    {
        private static string configPath = "ui_config.json";
        public static UserConfig Current { get; private set; } = new UserConfig();

        public static void Load()
        {
            if (File.Exists(configPath))
            {
                try
                {
                    string json = File.ReadAllText(configPath);
                    Current = JsonSerializer.Deserialize<UserConfig>(json) ?? new UserConfig();
                }
                catch { Current = new UserConfig(); }
            }
        }

        public static void Save()
        {
            try
            {
                string json = JsonSerializer.Serialize(Current, new JsonSerializerOptions { WriteIndented = true });
                File.WriteAllText(configPath, json);
            }
            catch { }
        }
    }
}""",

"MainWindow.axaml": """<Window xmlns="https://github.com/avaloniaui"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        xmlns:local="using:PrivacyGuardUI"
        x:Class="PrivacyGuardUI.MainWindow"
        Title="Privacy Guard - Premium" Height="650" Width="900"
        Background="#0B0910" WindowStartupLocation="CenterScreen"
        SystemDecorations="None" PointerPressed="Window_PointerPressed">
    <Grid>
        <Grid.ColumnDefinitions>
            <ColumnDefinition Width="220"/>
            <ColumnDefinition Width="*"/>
        </Grid.ColumnDefinitions>
        <Border Grid.Column="0" Background="#120E17" BorderBrush="#2D1F42" BorderThickness="0,0,1,0">
            <StackPanel Margin="15">
                <TextBlock Text="🛡️ PRIVACY GUARD" Foreground="#9D4EDD" FontSize="20" FontWeight="Bold" Margin="0,20,0,40" TextAlignment="Center"/>
                <Button x:Name="BtnDashboard" Content="📊 Dashboard" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" Margin="0,5" Click="BtnDashboard_Click"/>
                <Button x:Name="BtnQuarantine" Content="📁 Cuarentena" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" Margin="0,5" Click="BtnQuarantine_Click"/>
                <Button x:Name="BtnPlugins" Content="🔌 Plugins" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" Margin="0,5" Click="BtnPlugins_Click"/>
                <Button x:Name="BtnSettings" Content="⚙️ Ajustes" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" Margin="0,5" Click="BtnSettings_Click"/>
            </StackPanel>
        </Border>
        <Grid Grid.Column="1" Margin="25">
            <Grid.RowDefinitions>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="*"/>
            </Grid.RowDefinitions>
            <TextBlock x:Name="TxtSystemStatus" Text="Estado del Sistema" Foreground="White" FontSize="24" FontWeight="Bold" Margin="0,0,0,20"/>
            <Grid Grid.Row="1" Margin="0,0,0,20">
                <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="*"/>
                </Grid.ColumnDefinitions>
                <Border Grid.Column="0" Background="#1A1423" CornerRadius="10" Margin="0,0,10,0" Padding="15" BorderBrush="#2D1F42" BorderThickness="1">
                    <StackPanel>
                        <TextBlock x:Name="LblProtection" Text="PROTECCIÓN" Foreground="#A392B8" FontSize="11" FontWeight="Bold"/>
                        <TextBlock x:Name="TxtStatus" Text="Cargando..." Foreground="#00F5D4" FontSize="18" FontWeight="Bold" Margin="0,5,0,0"/>
                    </StackPanel>
                </Border>
                <Border Grid.Column="1" Background="#1A1423" CornerRadius="10" Margin="5,0,5,0" Padding="15" BorderBrush="#2D1F42" BorderThickness="1">
                    <StackPanel>
                        <TextBlock x:Name="LblThreats" Text="AMENAZAS" Foreground="#A392B8" FontSize="11" FontWeight="Bold"/>
                        <TextBlock x:Name="TxtThreats" Text="0" Foreground="#C77DFF" FontSize="18" FontWeight="Bold" Margin="0,5,0,0"/>
                    </StackPanel>
                </Border>
                <Border Grid.Column="2" Background="#1A1423" CornerRadius="10" Margin="10,0,0,0" Padding="15" BorderBrush="#2D1F42" BorderThickness="1">
                    <StackPanel>
                        <TextBlock x:Name="LblDirs" Text="DIRECTORIOS" Foreground="#A392B8" FontSize="11" FontWeight="Bold"/>
                        <TextBlock x:Name="TxtDirs" Text="3 Protegidos" Foreground="White" FontSize="14" FontWeight="Bold" Margin="0,5,0,0"/>
                    </StackPanel>
                </Border>
            </Grid>
            <StackPanel Grid.Row="2" Orientation="Horizontal" VerticalAlignment="Top" Margin="0,0,0,10">
                <Button x:Name="BtnStart" Content="▶ ACTIVAR ESCUDO" Width="200" Height="40" Background="#9D4EDD" Foreground="White" Click="BtnStart_Click"/>
                <Button x:Name="BtnStop" Content="⏹ DETENER" Width="200" Height="40" Background="#D90429" Foreground="White" Margin="20,0,0,0" Click="BtnStop_Click"/>
            </StackPanel>
            <TextBlock x:Name="TxtApiMsg" Grid.Row="3" Foreground="#FFD166" FontSize="12" Margin="0,0,0,10"/>
            <Border Grid.Row="4" Background="#1A1423" CornerRadius="10" BorderBrush="#2D1F42" BorderThickness="1" Padding="10">
                <Grid>
                    <TextBlock x:Name="TxtEmptyLogs" Text="Aún no hay actividad. El sistema está seguro." Foreground="#A392B8" HorizontalAlignment="Center" VerticalAlignment="Center" IsVisible="True"/>
                    <ListBox x:Name="LstLogs" Background="Transparent" BorderThickness="0" IsVisible="False">
                        <ListBox.ItemTemplate>
                            <DataTemplate x:DataType="local:LogEvento">
                                <StackPanel Margin="5">
                                    <TextBlock Text="{Binding Titulo}" Foreground="#E0D4F5" FontWeight="Bold"/>
                                    <TextBlock Text="{Binding Detalle}" Foreground="#A392B8" FontSize="12"/>
                                    <TextBlock Text="{Binding Fecha}" Foreground="#555" FontSize="10"/>
                                </StackPanel>
                            </DataTemplate>
                        </ListBox.ItemTemplate>
                    </ListBox>
                </Grid>
            </Border>
        </Grid>
    </Grid>
</Window>""",

"MainWindow.axaml.cs": """using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media;
using Avalonia.Threading;
using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

namespace PrivacyGuardUI
{
    public class LogEvento
    {
        public string Fecha { get; set; } = "";
        public string Titulo { get; set; } = "";
        public string Detalle { get; set; } = "";
    }

    public partial class MainWindow : Window
    {
        private static readonly HttpClient client = new HttpClient();
        private string apiUrl = "http://127.0.0.1:5000/api";
        private ObservableCollection<LogEvento> listaLogs = new ObservableCollection<LogEvento>();

        public MainWindow()
        {
            InitializeComponent();
            ConfigManager.Load();
            this.Opacity = ConfigManager.Current.Opacity;
            
            LstLogs.ItemsSource = listaLogs;
            ApplyLanguage();
            Task.Run(async () => await UpdateLoop());
        }

        public void ApplyLanguage()
        {
            string lang = ConfigManager.Current.Language;
            
            if (lang == "en_us") {
                BtnDashboard.Content = "📊 Dashboard";
                BtnQuarantine.Content = "📁 Quarantine";
                BtnPlugins.Content = "🔌 Plugins";
                BtnSettings.Content = "⚙️ Settings";
                TxtSystemStatus.Text = "System Status";
                LblProtection.Text = "PROTECTION";
                LblThreats.Text = "THREATS";
                LblDirs.Text = "DIRECTORIES";
                BtnStart.Content = "▶ ACTIVATE SHIELD";
                BtnStop.Content = "⏹ STOP";
                TxtEmptyLogs.Text = "No activity yet. System is safe.";
            } else if (lang == "pt_br") {
                BtnDashboard.Content = "📊 Painel";
                BtnQuarantine.Content = "📁 Quarentena";
                BtnPlugins.Content = "🔌 Plugins";
                BtnSettings.Content = "⚙️ Configurações";
                TxtSystemStatus.Text = "Status do Sistema";
                LblProtection.Text = "PROTEÇÃO";
                LblThreats.Text = "AMEAÇAS";
                LblDirs.Text = "DIRETÓRIOS";
                BtnStart.Content = "▶ ATIVAR ESCUDO";
                BtnStop.Content = "⏹ PARAR";
                TxtEmptyLogs.Text = "Nenhuma atividade ainda. O sistema está seguro.";
            } else {
                // Español por defecto
                BtnDashboard.Content = "📊 Dashboard";
                BtnQuarantine.Content = "📁 Cuarentena";
                BtnPlugins.Content = "🔌 Plugins";
                BtnSettings.Content = "⚙️ Ajustes";
                TxtSystemStatus.Text = "Estado del Sistema";
                LblProtection.Text = "PROTECCIÓN";
                LblThreats.Text = "AMENAZAS";
                LblDirs.Text = "DIRECTORIOS";
                BtnStart.Content = "▶ ACTIVAR ESCUDO";
                BtnStop.Content = "⏹ DETENER";
                TxtEmptyLogs.Text = "Aún no hay actividad. El sistema está seguro.";
            }
        }

        private void Window_PointerPressed(object? sender, PointerPressedEventArgs e)
        {
            if (e.GetCurrentPoint(this).Properties.IsLeftButtonPressed) BeginMoveDrag(e);
        }

        private void BtnDashboard_Click(object? sender, RoutedEventArgs e)
        {
            TxtApiMsg.Text = "Actualizando Dashboard...";
            Task.Run(async () => await FetchData()); 
        }

        private void BtnQuarantine_Click(object? sender, RoutedEventArgs e)
        {
            var qWindow = new Window { Title = "Cuarentena", Width = 400, Height = 300, Background = new SolidColorBrush(Color.Parse("#1A1423")), Content = new TextBlock { Text = "📁 Archivos en Cuarentena\\n\\n(Próximamente)", Foreground = Brushes.White, HorizontalAlignment = Avalonia.Layout.HorizontalAlignment.Center, VerticalAlignment = Avalonia.Layout.VerticalAlignment.Center, TextAlignment = TextAlignment.Center } };
            qWindow.ShowDialog(this);
        }

        private void BtnPlugins_Click(object? sender, RoutedEventArgs e)
        {
            var pWindow = new Window { Title = "Plugins", Width = 500, Height = 400, Background = new SolidColorBrush(Color.Parse("#1A1423")), Content = new StackPanel { Margin = new Thickness(20), Children = { new TextBlock { Text = "🔌 Extensiones y Plugins", Foreground = Brushes.White, FontSize = 20, FontWeight = FontWeight.Bold, Margin = new Thickness(0,0,0,20) }, new TextBlock { Text = "Plugins cargados desde /plugins:", Foreground = Brushes.Gray }, new TextBlock { Text = "✅ detector_password", Foreground = Brushes.SpringGreen, Margin = new Thickness(0,10,0,0) } } } };
            pWindow.ShowDialog(this);
        }

        private void BtnSettings_Click(object? sender, RoutedEventArgs e)
        {
            var settingsWindow = new SettingsWindow();
            settingsWindow.ShowDialog(this);
        }

        private async Task FetchData()
        {
            try
            {
                var statusResponse = await client.GetStringAsync($"{apiUrl}/status");
                var status = JsonDocument.Parse(statusResponse).RootElement.GetProperty("active").GetBoolean();
                var logsResponse = await client.GetStringAsync($"{apiUrl}/logs");
                var logs = JsonSerializer.Deserialize<LogEvento[]>(logsResponse);

                await Dispatcher.UIThread.InvokeAsync(() =>
                {
                    TxtStatus.Text = status ? "ACTIVA 🟢" : "DETENIDA 🔴";
                    TxtStatus.Foreground = status ? Brushes.SpringGreen : Brushes.Red;
                    TxtThreats.Text = logs?.Length.ToString() ?? "0";
                    TxtApiMsg.Text = "✅ Conectado al motor de Python.";
                    
                    listaLogs.Clear();
                    if (logs != null && logs.Length > 0)
                    {
                        TxtEmptyLogs.IsVisible = false;
                        LstLogs.IsVisible = true;
                        foreach (var log in logs) listaLogs.Add(log);
                    }
                    else
                    {
                        TxtEmptyLogs.IsVisible = true;
                        LstLogs.IsVisible = false;
                    }
                });
            }
            catch 
            {
                await Dispatcher.UIThread.InvokeAsync(() => {
                    TxtApiMsg.Text = "⚠️ Error: El motor de Python no está encendido.";
                    TxtStatus.Text = "DESCONECTADO";
                    TxtStatus.Foreground = Brushes.Gray;
                    TxtEmptyLogs.IsVisible = true;
                    LstLogs.IsVisible = false;
                });
            }
        }

        private async Task UpdateLoop()
        {
            while (true) { await FetchData(); await Task.Delay(3000); }
        }

        private async void BtnStart_Click(object? sender, RoutedEventArgs e)
        {
            TxtApiMsg.Text = "Enviando orden de activación...";
            var data = new StringContent("{\\"action\\": \\"start\\"}", Encoding.UTF8, "application/json");
            await client.PostAsync($"{apiUrl}/toggle", data);
        }

        private async void BtnStop_Click(object? sender, RoutedEventArgs e)
        {
            TxtApiMsg.Text = "Enviando orden de detención...";
            var data = new StringContent("{\\"action\\": \\"stop\\"}", Encoding.UTF8, "application/json");
            await client.PostAsync($"{apiUrl}/toggle", data);
        }
    }
}""",

"SettingsWindow.axaml": """<Window xmlns="https://github.com/avaloniaui"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        x:Class="PrivacyGuardUI.SettingsWindow"
        Title="Ajustes - Privacy Guard" Height="550" Width="500"
        Background="#0B0910" WindowStartupLocation="CenterOwner"
        SystemDecorations="None" PointerPressed="Window_PointerPressed">
    <Border BorderBrush="#9D4EDD" BorderThickness="2" CornerRadius="10" Padding="20">
        <Grid>
            <Grid.RowDefinitions>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="*"/>
                <RowDefinition Height="Auto"/>
            </Grid.RowDefinitions>
            <TextBlock Text="⚙️ Ajustes de la Aplicación" Foreground="#9D4EDD" FontSize="20" FontWeight="Bold" Margin="0,0,0,20"/>
            <ScrollViewer Grid.Row="1">
                <StackPanel>
                    <TextBlock Text="Idioma:" Foreground="White" FontSize="14" Margin="0,10,0,5"/>
                    <ComboBox x:Name="CmbIdioma" HorizontalAlignment="Stretch" SelectionChanged="CmbIdioma_SelectionChanged">
                        <ComboBoxItem>Español (LatAm)</ComboBoxItem>
                        <ComboBoxItem>Español (España)</ComboBoxItem>
                        <ComboBoxItem>English (US)</ComboBoxItem>
                        <ComboBoxItem>English (UK)</ComboBoxItem>
                        <ComboBoxItem>Português (Brasil)</ComboBoxItem>
                        <ComboBoxItem>Русский</ComboBoxItem>
                    </ComboBox>
                    <TextBlock Text="Fondo de Pantalla (Imagen o GIF):" Foreground="White" FontSize="14" Margin="0,20,0,5"/>
                    <Button Content="🖼️ Elegir Fondo" HorizontalAlignment="Stretch" Background="#9D4EDD" Foreground="White" Click="BtnSelectBg_Click"/>
                    <TextBlock x:Name="TxtBgPath" Text="Ninguno seleccionado" Foreground="Gray" FontSize="11" Margin="0,5,0,0"/>
                    <Button Content="❌ Quitar Fondo" HorizontalAlignment="Stretch" Background="Transparent" BorderBrush="#D90429" BorderThickness="1" Foreground="#D90429" Margin="0,5,0,0" Click="BtnRemoveBg_Click"/>
                    <TextBlock Text="Color Principal (Botones):" Foreground="White" FontSize="14" Margin="0,20,0,5"/>
                    <TextBox x:Name="TxtColor" Text="#9D4EDD" HorizontalAlignment="Stretch"/>
                    <TextBlock Text="Opacidad de la Ventana (Cristal):" Foreground="White" FontSize="14" Margin="0,20,0,5"/>
                    <Slider x:Name="SldOpacity" Minimum="0.3" Maximum="1.0" ValueChanged="SldOpacity_ValueChanged" />
                </StackPanel>
            </ScrollViewer>
            <Button Grid.Row="2" Content="Guardar y Cerrar" HorizontalAlignment="Right" Width="150" Height="35" Background="#9D4EDD" Foreground="White" Click="BtnClose_Click" Margin="0,10,0,0"/>
        </Grid>
    </Border>
</Window>""",

"SettingsWindow.axaml.cs": """using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media;
using Avalonia.Platform.Storage;
using System.Linq;
using System.Threading.Tasks;

namespace PrivacyGuardUI
{
    public partial class SettingsWindow : Window
    {
        public SettingsWindow()
        {
            InitializeComponent();
            // Cargar la configuración actual en los controles visuales
            SldOpacity.Value = ConfigManager.Current.Opacity;
            TxtBgPath.Text = string.IsNullOrEmpty(ConfigManager.Current.BgPath) ? "Ninguno seleccionado" : ConfigManager.Current.BgPath;
            
            // Mapear el índice de idioma
            if (ConfigManager.Current.Language == "en_us") CmbIdioma.SelectedIndex = 2;
            else if (ConfigManager.Current.Language == "pt_br") CmbIdioma.SelectedIndex = 4;
            else CmbIdioma.SelectedIndex = 0; // Español por defecto
        }

        private void Window_PointerPressed(object? sender, PointerPressedEventArgs e)
        {
            if (e.GetCurrentPoint(this).Properties.IsLeftButtonPressed) BeginMoveDrag(e);
        }

        private void CmbIdioma_SelectionChanged(object? sender, SelectionChangedEventArgs e)
        {
            int idx = CmbIdioma.SelectedIndex;
            if (idx == 2) ConfigManager.Current.Language = "en_us";
            else if (idx == 4) ConfigManager.Current.Language = "pt_br";
            else ConfigManager.Current.Language = "es_latam"; // 0, 1, 3, 5 caen aquí por simplicidad
            
            // Aplicar cambio visual en la ventana principal al instante
            if (this.Owner is MainWindow main) main.ApplyLanguage();
        }

        private void SldOpacity_ValueChanged(object? sender, RangeBaseValueChangedEventArgs e)
        {
            ConfigManager.Current.Opacity = SldOpacity.Value;
            if (this.Owner != null) this.Owner.Opacity = SldOpacity.Value;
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
            ConfigManager.Save(); // Guardar todo en el disco antes de cerrar
            this.Close();
        }
    }
}"""
}

for filename, content in files.items():
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
print("✅ ¡Todos los archivos generados con persistencia de datos y traducciones!")
