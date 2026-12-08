using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media;
using Avalonia.Threading;
using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.Diagnostics;
using System.IO;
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
        public string Tipo { get; set; } = "";
        public string Pid { get; set; } = "0";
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
            
            // Quitamos la opacidad al iniciar para evitar que el texto desaparezca
            // this.Opacity = ConfigManager.Current.Opacity; 
            
            LstLogs.ItemsSource = listaLogs;
            ApplyLanguage();
            Task.Run(async () =>
            {
                await IniciarMotorSiHaceFalta();
                await UpdateLoop();
            });
        }

        // Si el motor (privacy_guard_engine) no responde y esta junto a la
        // aplicacion, se arranca automaticamente.
        private async Task IniciarMotorSiHaceFalta()
        {
            try
            {
                await client.GetStringAsync($"{apiUrl}/status");
                return; // ya esta encendido
            }
            catch { }

            string nombre = OperatingSystem.IsWindows() ? "privacy_guard_engine.exe" : "privacy_guard_engine";
            string ruta = Path.Combine(AppContext.BaseDirectory, nombre);
            if (!File.Exists(ruta)) return;

            try
            {
                Process.Start(new ProcessStartInfo { FileName = ruta, UseShellExecute = false, CreateNoWindow = true });
                for (int i = 0; i < 20; i++) // esperar hasta 10 s a que responda
                {
                    await Task.Delay(500);
                    try { await client.GetStringAsync($"{apiUrl}/status"); return; } catch { }
                }
            }
            catch (Exception ex)
            {
                await Dispatcher.UIThread.InvokeAsync(() => TxtApiMsg.Text = $"⚠️ No se pudo iniciar el motor: {ex.Message}");
            }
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

        // Ventana de cuarentena: lista real desde el motor, con restaurar y borrar.
        private async void BtnQuarantine_Click(object? sender, RoutedEventArgs e)
        {
            var lista = new StackPanel { Spacing = 6 };
            var win = new Window
            {
                Title = "Cuarentena", Width = 620, Height = 460,
                Background = new SolidColorBrush(Color.Parse("#1A1423")),
                Content = new DockPanel
                {
                    Margin = new Thickness(16),
                    Children =
                    {
                        new TextBlock { Text = "📁 Archivos en Cuarentena", Foreground = Brushes.White, FontSize = 20, FontWeight = FontWeight.Bold, Margin = new Thickness(0, 0, 0, 12), [DockPanel.DockProperty] = Dock.Top },
                        new ScrollViewer { Content = lista }
                    }
                }
            };
            async Task Recargar()
            {
                lista.Children.Clear();
                ArchivoCuarentena[]? items = null;
                try { items = await ApiClient.Cuarentena(); }
                catch { lista.Children.Add(Texto("⚠️ El motor no está encendido.", Brushes.Orange)); return; }
                if (items == null || items.Length == 0) { lista.Children.Add(Texto("No hay archivos bloqueados.", Brushes.Gray)); return; }
                foreach (var it in items)
                {
                    var estado = Texto("", Brushes.Orange);
                    var btnRest = new Button { Content = "Restaurar", Background = Brushes.SeaGreen, Foreground = Brushes.White };
                    var btnDel = new Button { Content = "🗑️ Borrar", Background = Brushes.Firebrick, Foreground = Brushes.White };
                    btnRest.Click += async (_, _) =>
                    {
                        var r = await ApiClient.Restaurar(it.File);
                        if (r.Success) await Recargar(); else estado.Text = $"⚠️ {r.Error}";
                    };
                    btnDel.Click += async (_, _) =>
                    {
                        var r = await ApiClient.Borrar(it.File);
                        if (r.Success) await Recargar(); else estado.Text = $"⚠️ {r.Error}";
                    };
                    lista.Children.Add(new Border
                    {
                        BorderBrush = new SolidColorBrush(Color.Parse("#2D1F42")), BorderThickness = new Thickness(1), CornerRadius = new CornerRadius(6), Padding = new Thickness(10),
                        Child = new StackPanel
                        {
                            Spacing = 4,
                            Children =
                            {
                                Texto($"📄 {System.IO.Path.GetFileName(it.Original_Path)}", Brushes.White, true),
                                Texto($"{it.Reason}  ·  {it.Original_Path}", Brushes.Gray),
                                new StackPanel { Orientation = Avalonia.Layout.Orientation.Horizontal, Spacing = 8, Children = { btnRest, btnDel } },
                                estado
                            }
                        }
                    });
                }
            }
            await Recargar();
            await win.ShowDialog(this);
        }

        private static TextBlock Texto(string t, IBrush color, bool negrita = false) =>
            new TextBlock { Text = t, Foreground = color, TextWrapping = TextWrapping.Wrap, FontWeight = negrita ? FontWeight.Bold : FontWeight.Normal };

        // Reglas de deteccion (YARA) cargadas por el motor.
        private async void BtnPlugins_Click(object? sender, RoutedEventArgs e)
        {
            var panel = new StackPanel { Margin = new Thickness(20), Spacing = 6 };
            panel.Children.Add(new TextBlock { Text = "🔌 Reglas de detección", Foreground = Brushes.White, FontSize = 20, FontWeight = FontWeight.Bold, Margin = new Thickness(0, 0, 0, 12) });
            try
            {
                var reglas = await ApiClient.Reglas() ?? Array.Empty<string>();
                panel.Children.Add(Texto($"{reglas.Length} reglas YARA cargadas en el motor:", Brushes.Gray));
                foreach (var r in reglas) panel.Children.Add(Texto($"✅ {r}", Brushes.SpringGreen));
            }
            catch { panel.Children.Add(Texto("⚠️ El motor no está encendido.", Brushes.Orange)); }
            await new Window { Title = "Reglas", Width = 500, Height = 420, Background = new SolidColorBrush(Color.Parse("#1A1423")), Content = new ScrollViewer { Content = panel } }.ShowDialog(this);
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
                var est = await ApiClient.Estado();
                var status = est?.Active ?? false;
                var amenazas = est?.Threats ?? 0;
                var logs = await ApiClient.Logs();

                await Dispatcher.UIThread.InvokeAsync(() =>
                {
                    TxtStatus.Text = status ? "ACTIVA 🟢" : "DETENIDA 🔴";
                    TxtStatus.Foreground = status ? Brushes.SpringGreen : Brushes.Red;
                    TxtThreats.Text = amenazas.ToString();
                    TxtApiMsg.Text = $"✅ Conectado al motor {est?.Engine} {est?.Version}";
                    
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

        private async void BtnStart_Click(object? sender, RoutedEventArgs e) => await EnviarToggle("start", "Enviando orden de activación...");

        private async void BtnStop_Click(object? sender, RoutedEventArgs e) => await EnviarToggle("stop", "Enviando orden de detención...");

        private async Task EnviarToggle(string accion, string mensaje)
        {
            TxtApiMsg.Text = mensaje;
            try
            {
                var r = await ApiClient.Toggle(accion);
                if (!r.Success) { TxtApiMsg.Text = $"⚠️ El motor rechazó la orden: {r.Error}"; return; }
                await FetchData();
            }
            catch (Exception ex)
            {
                TxtApiMsg.Text = $"⚠️ No se pudo contactar con el motor: {ex.Message}";
            }
        }
    }
}