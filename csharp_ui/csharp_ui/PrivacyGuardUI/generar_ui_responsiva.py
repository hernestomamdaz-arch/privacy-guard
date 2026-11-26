files = {
"App.axaml": """<Application xmlns="https://github.com/avaloniaui"
             xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
             x:Class="PrivacyGuardUI.App"
             RequestedThemeVariant="Dark">
    <Application.Styles>
        <FluentTheme />
    </Application.Styles>
</Application>""",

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
            <!-- Hacemos la barra lateral flexible pero con un mínimo para que no se corte -->
            <ColumnDefinition Width="Auto" MinWidth="220" MaxWidth="280"/>
            <ColumnDefinition Width="*"/>
        </Grid.ColumnDefinitions>

        <!-- BARRA LATERAL -->
        <Border Grid.Column="0" Background="#120E17" BorderBrush="#2D1F42" BorderThickness="0,0,1,0" Padding="15,20">
            <StackPanel>
                <!-- Título responsivo con TextWrapping -->
                <TextBlock Text="🛡️ PRIVACY GUARD" Foreground="#9D4EDD" FontSize="18" FontWeight="Bold" Margin="0,0,0,30" TextAlignment="Center" TextWrapping="Wrap"/>
                
                <Button Content="📊 Dashboard" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnDashboard_Click"/>
                <Button Content="📁 Cuarentena" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnQuarantine_Click"/>
                <Button Content="🔌 Plugins" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnPlugins_Click"/>
                <Button Content="⚙️ Ajustes" Background="Transparent" Foreground="#E0D4F5" HorizontalAlignment="Stretch" HorizontalContentAlignment="Left" Padding="10,8" Margin="0,4" Click="BtnSettings_Click"/>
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

            <!-- TARJETAS (Usando Grid Uniforme para que se adapten) -->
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

            <!-- BOTONES ACCIÓN -->
            <StackPanel Grid.Row="2" Orientation="Horizontal" VerticalAlignment="Top" Margin="0,0,0,10">
                <Button x:Name="BtnStart" Content="▶ ACTIVAR ESCUDO" MinWidth="180" Height="40" Background="#9D4EDD" Foreground="White" Click="BtnStart_Click"/>
                <Button x:Name="BtnStop" Content="⏹ DETENER" MinWidth="180" Height="40" Background="#D90429" Foreground="White" Margin="20,0,0,0" Click="BtnStop_Click"/>
            </StackPanel>

            <TextBlock x:Name="TxtApiMsg" Grid.Row="3" Foreground="#FFD166" FontSize="12" Margin="0,0,0,10" TextWrapping="Wrap"/>

            <!-- HISTORIAL -->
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
</Window>"""
}

for filename, content in files.items():
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
print("✅ Interfaz actualizada con fuentes y diseño responsivo.")
