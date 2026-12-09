using System.Diagnostics;
using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;
using Avalonia.Controls;
using Avalonia.Interactivity;
using Avalonia.Media;
using Avalonia.Platform.Storage;

namespace KairoSettings;

public partial class MainWindow : Window
{

    // Valores tal como se cargaron (clave → valor en sintaxis TOML).
    // Al guardar solo se envían las claves que cambiaron.
    private Dictionary<string, string> _original = new();
    private Tienda.Catalogo _catalogo = Tienda.Cargar();

    public MainWindow()
    {
        InitializeComponent();
        Acento.TextChanged += (_, _) => ActualizarMuestra();
        Opened += async (_, _) => await CargarAsync();
    }

    // ───────────────────────── carga ─────────────────────────

    private async Task CargarAsync()
    {
        try
        {
            var cfg = await KairoCli.LeerConfigAsync() ?? throw new InvalidOperationException("respuesta vacía");
            var ap = cfg["apariencia"]!;
            var ba = cfg["barra"]!;
            var at = cfg["atajos"]!;
            var ge = cfg["general"]!;

            ModoOscuro.IsChecked = Str(ap["modo"]) != "claro";
            Fondo.Text = Str(ap["fondo"]);
            ColoresDelFondo.IsChecked = ap["colores_del_fondo"]?.GetValue<bool>() ?? true;
            Acento.Text = Str(ap["acento"]);
            Redondeo.Value = ap["redondeo"]?.GetValue<double>() ?? 14;
            Opacidad.Value = ap["opacidad"]?.GetValue<double>() ?? 0.92;
            Fuente.Text = Str(ap["fuente"]);
            TamanoFuente.Value = (decimal)(ap["tamano_fuente"]?.GetValue<double>() ?? 11);
            Animaciones.IsChecked = ap["animaciones"]?.GetValue<bool>() ?? true;

            Posicion.SelectedIndex = Str(ba["posicion"]) == "abajo" ? 1 : 0;
            Altura.Value = (decimal)(ba["altura"]?.GetValue<double>() ?? 36);
            Espacios.Value = (decimal)(ba["espacios_de_trabajo"]?.GetValue<double>() ?? 8);
            FormatoReloj.Text = Str(ba["formato_reloj"]);
            Izquierda.Text = Lista(ba["izquierda"]);
            Centro.Text = Lista(ba["centro"]);
            Derecha.Text = Lista(ba["derecha"]);

            AtajoLanzador.Text = Str(at["lanzador"]);
            AtajoPanel.Text = Str(at["panel"]);
            AtajoSesion.Text = Str(at["sesion"]);
            AtajoTerminal.Text = Str(at["terminal"]);
            AtajoArchivos.Text = Str(at["archivos"]);
            Terminal.Text = Str(ge["terminal"]);
            Archivos.Text = Str(ge["archivos"]);

            _original = ValoresActuales();
            await CargarPluginsAsync();
            CargarTienda();
            Estado.Text = "Listo. Cambia lo que quieras y pulsa «Guardar y aplicar».";
        }
        catch (Exception e)
        {
            Estado.Text = "No se pudo leer la configuración: " + e.Message;
            BotonGuardar.IsEnabled = false;
        }
    }

    private async Task CargarPluginsAsync()
    {
        var plugins = await KairoCli.ListarPluginsAsync();
        ListaPlugins.ItemsSource = plugins;
        SinPlugins.IsVisible = plugins.Count == 0;
    }

    private void CargarTienda()
    {
        _catalogo = Tienda.Cargar();
        ListaPacks.ItemsSource = _catalogo.Packs;
        BotonPatrocinar.IsVisible = !string.IsNullOrEmpty(_catalogo.Proyecto.Patrocinar);
        BotonDonar.IsVisible = !string.IsNullOrEmpty(_catalogo.Proyecto.Donar);
        BotonWeb.IsVisible = !string.IsNullOrEmpty(_catalogo.Proyecto.Web);
    }

    private static string Str(JsonNode? n) => n?.GetValue<string>() ?? "";

    private static string Lista(JsonNode? n) =>
        n is JsonArray a ? string.Join(", ", a.Select(x => x?.GetValue<string>() ?? "")) : "";

    // ───────────────────────── guardado ─────────────────────────

    private static string Texto(string? s) => KairoCli.TextoToml(s ?? "");

    private static string ListaDe(string? s) =>
        KairoCli.ListaToml((s ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries));

    private static string Num(double v) => v.ToString("0.##", CultureInfo.InvariantCulture);

    private static string Bool(bool? b) => b == true ? "true" : "false";

    /// <summary>Lee todos los controles y devuelve clave → valor TOML.</summary>
    private Dictionary<string, string> ValoresActuales() => new()
    {
        ["apariencia.modo"] = Texto(ModoOscuro.IsChecked == true ? "oscuro" : "claro"),
        ["apariencia.fondo"] = Texto(Fondo.Text),
        ["apariencia.colores_del_fondo"] = Bool(ColoresDelFondo.IsChecked),
        ["apariencia.acento"] = Texto(Acento.Text?.Trim()),
        ["apariencia.redondeo"] = Num(Math.Round(Redondeo.Value)),
        ["apariencia.opacidad"] = Num(Opacidad.Value),
        ["apariencia.fuente"] = Texto(Fuente.Text),
        ["apariencia.tamano_fuente"] = Num((double)(TamanoFuente.Value ?? 11)),
        ["apariencia.animaciones"] = Bool(Animaciones.IsChecked),
        ["barra.posicion"] = Texto(Posicion.SelectedIndex == 1 ? "abajo" : "arriba"),
        ["barra.altura"] = Num((double)(Altura.Value ?? 36)),
        ["barra.espacios_de_trabajo"] = Num((double)(Espacios.Value ?? 8)),
        ["barra.formato_reloj"] = Texto(FormatoReloj.Text),
        ["barra.izquierda"] = ListaDe(Izquierda.Text),
        ["barra.centro"] = ListaDe(Centro.Text),
        ["barra.derecha"] = ListaDe(Derecha.Text),
        ["atajos.lanzador"] = Texto(AtajoLanzador.Text),
        ["atajos.panel"] = Texto(AtajoPanel.Text),
        ["atajos.sesion"] = Texto(AtajoSesion.Text),
        ["atajos.terminal"] = Texto(AtajoTerminal.Text),
        ["atajos.archivos"] = Texto(AtajoArchivos.Text),
        ["general.terminal"] = Texto(Terminal.Text),
        ["general.archivos"] = Texto(Archivos.Text),
    };

    private async void Guardar(object? sender, RoutedEventArgs e)
    {
        var actuales = ValoresActuales();
        var cambios = actuales.Where(kv => !_original.TryGetValue(kv.Key, out var o) || o != kv.Value).ToList();
        if (cambios.Count == 0)
        {
            Estado.Text = "No hay cambios que guardar.";
            return;
        }

        BotonGuardar.IsEnabled = false;
        var errores = new List<string>();
        foreach (var (clave, valor) in cambios)
        {
            Estado.Text = $"Guardando {clave}…";
            var r = await KairoCli.PonerAsync(clave, valor);
            if (r.Ok) _original[clave] = valor;
            else errores.Add(r.Error.Replace("error: ", ""));
        }
        BotonGuardar.IsEnabled = true;
        Estado.Text = errores.Count == 0
            ? $"✔ {cambios.Count} cambio(s) guardado(s) y aplicado(s)."
            : "✗ " + string.Join(" · ", errores);
    }

    private async void Recargar(object? sender, RoutedEventArgs e) => await CargarAsync();

    // ───────────────────────── apariencia ─────────────────────────

    private void ActualizarMuestra()
    {
        MuestraAcento.Background = Color.TryParse(Acento.Text?.Trim(), out var c)
            ? new SolidColorBrush(c)
            : Brushes.Transparent;
    }

    private async void ElegirFondo(object? sender, RoutedEventArgs e)
    {
        var archivos = await StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
        {
            Title = "Elige un fondo de pantalla",
            AllowMultiple = false,
            FileTypeFilter = [new FilePickerFileType("Imágenes") { Patterns = ["*.jpg", "*.jpeg", "*.png", "*.webp"] }],
        });
        var ruta = archivos.FirstOrDefault()?.TryGetLocalPath();
        if (ruta is null) return;

        Fondo.Text = ruta;
        Estado.Text = "Aplicando fondo y generando colores…";
        var r = await KairoCli.EjecutarAsync("wallpaper", ruta);
        Estado.Text = r.Ok ? "✔ Fondo aplicado y colores actualizados." : "✗ " + r.Error;
        if (r.Ok) _original["apariencia.fondo"] = Texto(ruta);
    }

    // ───────────────────────── plugins ─────────────────────────

    private async void AlternarPlugin(object? sender, RoutedEventArgs e)
    {
        if (sender is not CheckBox { DataContext: PluginInfo p } casilla) return;
        var activar = casilla.IsChecked == true;
        var r = await KairoCli.EjecutarAsync("plugin", activar ? "enable" : "disable", p.Nombre);
        Estado.Text = r.Ok
            ? $"✔ Plugin «{p.Nombre}» {(activar ? "activado" : "desactivado")}."
                + (activar && p.Lugar == "barra" ? " Añádelo a un lado de la barra en la pestaña Barra." : "")
            : "✗ " + r.Error;
        await CargarPluginsAsync();
    }

    private async void CrearPlugin(object? sender, RoutedEventArgs e)
    {
        var nombre = NombrePlugin.Text?.Trim() ?? "";
        var lugar = LugarPlugin.SelectedIndex == 1 ? "panel" : "barra";
        var r = await KairoCli.EjecutarAsync("plugin", "new", nombre, "--lugar", lugar);
        Estado.Text = r.Ok ? $"✔ Plugin «{nombre}» creado. Edita su Widget.qml y actívalo aquí." : "✗ " + r.Error;
        if (r.Ok)
        {
            NombrePlugin.Text = "";
            await CargarPluginsAsync();
        }
    }

    private void AbrirCarpetaPlugins(object? sender, RoutedEventArgs e)
    {
        var dir = Path.Combine(
            Environment.GetEnvironmentVariable("XDG_CONFIG_HOME") is { Length: > 0 } x
                ? x
                : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".config"),
            "kairo", "plugins");
        Directory.CreateDirectory(dir);
        try
        {
            var psi = new ProcessStartInfo("xdg-open") { UseShellExecute = false };
            psi.ArgumentList.Add(dir);
            Process.Start(psi);
        }
        catch
        {
            Estado.Text = "Carpeta de plugins: " + dir;
        }
    }

    // ───────────────────────── apoyar ─────────────────────────

    private void Patrocinar(object? sender, RoutedEventArgs e) => Tienda.AbrirEnlace(_catalogo.Proyecto.Patrocinar);
    private void Donar(object? sender, RoutedEventArgs e) => Tienda.AbrirEnlace(_catalogo.Proyecto.Donar);
    private void AbrirWeb(object? sender, RoutedEventArgs e) => Tienda.AbrirEnlace(_catalogo.Proyecto.Web);
    private void AbrirPack(object? sender, RoutedEventArgs e) => Tienda.AbrirEnlace((sender as Button)?.Tag as string);
}
