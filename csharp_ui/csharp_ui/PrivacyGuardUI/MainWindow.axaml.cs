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

        // La API devuelve las claves en minusculas ("fecha", "titulo"...).
        private static readonly JsonSerializerOptions jsonOptions = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };

        // Token que crea el motor (api_server.py) en la carpeta de datos del usuario.
        private static string LeerToken()
        {
            try
            {
                string carpeta = OperatingSystem.IsWindows() ? "PrivacyGuard" : "privacy_guard";
                string ruta = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), carpeta, "api_token");
                return File.Exists(ruta) ? File.ReadAllText(ruta).Trim() : "";
            }
            catch { return ""; }
        }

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

        private void BtnQuarantine_Click(object? sender, RoutedEventArgs e)
        {
            var qWindow = new Window { Title = "Cuarentena", Width = 400, Height = 300, Background = new SolidColorBrush(Color.Parse("#1A1423")), Content = new TextBlock { Text = "📁 Archivos en Cuarentena\n\n(Próximamente)", Foreground = Brushes.White, HorizontalAlignment = Avalonia.Layout.HorizontalAlignment.Center, VerticalAlignment = Avalonia.Layout.VerticalAlignment.Center, TextAlignment = TextAlignment.Center } };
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
                var statusRoot = JsonDocument.Parse(statusResponse).RootElement;
                var status = statusRoot.GetProperty("active").GetBoolean();
                var logsResponse = await client.GetStringAsync($"{apiUrl}/logs");
                var logs = JsonSerializer.Deserialize<LogEvento[]>(logsResponse, jsonOptions);
                int amenazas = 0;
                if (statusRoot.TryGetProperty("threats", out var t)) amenazas = t.GetInt32();
                else if (logs != null) foreach (var l in logs) if (l.Tipo is "Amenaza" or "Ransomware" or "Proceso") amenazas++;

                await Dispatcher.UIThread.InvokeAsync(() =>
                {
                    TxtStatus.Text = status ? "ACTIVA 🟢" : "DETENIDA 🔴";
                    TxtStatus.Foreground = status ? Brushes.SpringGreen : Brushes.Red;
                    TxtThreats.Text = amenazas.ToString();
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

        private async void BtnStart_Click(object? sender, RoutedEventArgs e) => await EnviarToggle("start", "Enviando orden de activación...");

        private async void BtnStop_Click(object? sender, RoutedEventArgs e) => await EnviarToggle("stop", "Enviando orden de detención...");

        private async Task EnviarToggle(string accion, string mensaje)
        {
            TxtApiMsg.Text = mensaje;
            try
            {
                var req = new HttpRequestMessage(HttpMethod.Post, $"{apiUrl}/toggle")
                {
                    Content = new StringContent($"{{\"action\": \"{accion}\"}}", Encoding.UTF8, "application/json")
                };
                req.Headers.Add("X-PG-Token", LeerToken());
                var resp = await client.SendAsync(req);
                if (!resp.IsSuccessStatusCode)
                {
                    var cuerpo = await resp.Content.ReadAsStringAsync();
                    TxtApiMsg.Text = $"⚠️ El motor rechazó la orden ({(int)resp.StatusCode}): {cuerpo}";
                    return;
                }
                await FetchData();
            }
            catch (Exception ex)
            {
                TxtApiMsg.Text = $"⚠️ No se pudo contactar con el motor: {ex.Message}";
            }
        }
    }
}