files = {
"MainWindow.axaml": """<Window xmlns="https://github.com/avaloniaui"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        xmlns:local="using:PrivacyGuardUI"
        x:Class="PrivacyGuardUI.MainWindow"
        Title="Privacy Guard" Height="650" Width="900" MinWidth="800" MinHeight="600"
        Background="#0B0910" WindowStartupLocation="CenterScreen"
        SystemDecorations="None" PointerPressed="Window_PointerPressed"
        FontFamily="Rubik, Inter, JetBrainsMono Nerd Font, Segoe UI, Cantarell, Ubuntu, sans-serif">
    
    <Grid>
        <Grid.ColumnDefinitions>
            <ColumnDefinition Width="Auto" MinWidth="220" MaxWidth="280"/>
            <ColumnDefinition Width="*"/>
        </Grid.ColumnDefinitions>

        <!-- BARRA LATERAL -->
        <Border Grid.Column="0" Background="#120E17" BorderBrush="#2D1F42" BorderThickness="0,0,1,0" Padding="15,20">
            <StackPanel>
                <TextBlock Text="🛡️ PRIVACY GUARD" Foreground="#9D4EDD" FontSize="18" FontWeight="Bold" Margin="0,0,0,30" TextAlignment="Center" TextWrapping="Wrap"/>
                
                <!-- AQUÍ ESTÁN LOS x:Name QUE FALTABAN -->
                <Button x:Name="BtnDashboard" Content="📊 Dashboard" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnDashboard_Click"/>
                <Button x:Name="BtnQuarantine" Content="📁 Cuarentena" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnQuarantine_Click"/>
                <Button x:Name="BtnPlugins" Content="🔌 Plugins" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnPlugins_Click"/>
                <Button x:Name="BtnSettings" Content="⚙️ Ajustes" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnSettings_Click"/>
            </StackPanel>
        </Border>

        <!-- PANEL PRINCIPAL -->
        <Grid Grid.Column="1" Margin="25">
            <Grid.RowDefinitions>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="*"/>
            </Grid.RowDefinitions>

            <TextBlock x:Name="TxtSystemStatus" Text="Estado del Sistema" Foreground="White" FontSize="24" FontWeight="Bold" Margin="0,0,0,20" TextWrapping="Wrap"/>

            <Grid Grid.Row="1" Margin="0,0,0,20">
                <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="*"/>
                </Grid.ColumnDefinitions>

                <Border Grid.Column="0" Background="#1A1423" CornerRadius="10" Margin="0,0,8,0" Padding="15" BorderBrush="#2D1F42" BorderThickness="1">
                    <StackPanel>
                        <TextBlock x:Name="LblProtection" Text="PROTECCIÓN" Foreground="#A392B8" FontSize="11" FontWeight="Bold" TextTrimming="CharacterEllipsis"/>
                        <TextBlock x:Name="TxtStatus" Text="Cargando..." Foreground="#00F5D4" FontSize="18" FontWeight="Bold" Margin="0,5,0,0"/>
                    </StackPanel>
                </Border>

                <Border Grid.Column="1" Background="#1A1423" CornerRadius="10" Margin="8,0" Padding="15" BorderBrush="#2D1F42" BorderThickness="1">
                    <StackPanel>
                        <TextBlock x:Name="LblThreats" Text="AMENAZAS" Foreground="#A392B8" FontSize="11" FontWeight="Bold" TextTrimming="CharacterEllipsis"/>
                        <TextBlock x:Name="TxtThreats" Text="0" Foreground="#C77DFF" FontSize="18" FontWeight="Bold" Margin="0,5,0,0"/>
                    </StackPanel>
                </Border>

                <Border Grid.Column="2" Background="#1A1423" CornerRadius="10" Margin="8,0,0,0" Padding="15" BorderBrush="#2D1F42" BorderThickness="1">
                    <StackPanel>
                        <TextBlock x:Name="LblDirs" Text="DIRECTORIOS" Foreground="#A392B8" FontSize="11" FontWeight="Bold" TextTrimming="CharacterEllipsis"/>
                        <TextBlock x:Name="TxtDirs" Text="3 Protegidos" Foreground="White" FontSize="14" FontWeight="Bold" Margin="0,5,0,0"/>
                    </StackPanel>
                </Border>
            </Grid>

            <StackPanel Grid.Row="2" Orientation="Horizontal" VerticalAlignment="Top" Margin="0,0,0,10">
                <Button x:Name="BtnStart" Content="▶ ACTIVAR ESCUDO" MinWidth="180" Height="40" Background="#9D4EDD" Foreground="White" Click="BtnStart_Click"/>
                <Button x:Name="BtnStop" Content="⏹ DETENER" MinWidth="180" Height="40" Background="#D90429" Foreground="White" Margin="20,0,0,0" Click="BtnStop_Click"/>
            </StackPanel>

            <TextBlock x:Name="TxtApiMsg" Grid.Row="3" Foreground="#FFD166" FontSize="12" Margin="0,0,0,10" TextWrapping="Wrap"/>

            <Border Grid.Row="4" Background="#1A1423" CornerRadius="10" BorderBrush="#2D1F42" BorderThickness="1" Padding="10">
                <Grid>
                    <TextBlock x:Name="TxtEmptyLogs" Text="Aún no hay actividad. El sistema está seguro." Foreground="#A392B8" HorizontalAlignment="Center" VerticalAlignment="Center" IsVisible="True" TextWrapping="Wrap"/>
                    
                    <ListBox x:Name="LstLogs" Background="Transparent" BorderThickness="0" IsVisible="False">
                        <ListBox.ItemTemplate>
                            <DataTemplate x:DataType="local:LogEvento">
                                <StackPanel Margin="5">
                                    <TextBlock Text="{Binding Titulo}" Foreground="#E0D4F5" FontWeight="Bold" TextWrapping="Wrap"/>
                                    <TextBlock Text="{Binding Detalle}" Foreground="#A392B8" FontSize="12" TextWrapping="Wrap"/>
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
}"""
}

for filename, content in files.items():
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
print("✅ Archivos sincronizados correctamente.")
