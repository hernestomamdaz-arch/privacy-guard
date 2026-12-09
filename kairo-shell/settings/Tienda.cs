using System.Diagnostics;
using System.Text.Json;

namespace KairoSettings;

public record PackPremium(string Id, string Nombre, string Descripcion, string Tipo, string Precio, string Url)
{
    public string Etiqueta => $"{Tipo.ToUpperInvariant()} · {Precio}";
}

/// <summary>
/// Apartado "Apoyar": enlaces de donación y catálogo de packs premium.
/// El catálogo es un archivo local (catalog.json); la app no hace ninguna
/// conexión a internet por su cuenta, solo abre enlaces cuando el usuario pulsa.
/// </summary>
public static class Tienda
{
    public record Enlaces(string? Patrocinar, string? Donar, string? Web);

    public record Catalogo(Enlaces Proyecto, List<PackPremium> Packs);

    private static IEnumerable<string> Rutas()
    {
        var datos = Environment.GetEnvironmentVariable("XDG_DATA_HOME");
        if (string.IsNullOrEmpty(datos))
            datos = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".local", "share");
        yield return Path.Combine(datos, "kairo", "catalog.json");
        yield return "/usr/share/kairo/catalog.json";
        yield return Path.Combine(AppContext.BaseDirectory, "catalog.json");
    }

    public static Catalogo Cargar()
    {
        var opciones = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
        foreach (var ruta in Rutas())
        {
            if (!File.Exists(ruta)) continue;
            try
            {
                var c = JsonSerializer.Deserialize<Catalogo>(File.ReadAllText(ruta), opciones);
                if (c is not null) return c;
            }
            catch (JsonException) { /* probamos la siguiente ruta */ }
        }
        return new Catalogo(new Enlaces(null, null, null), []);
    }

    public static void AbrirEnlace(string? url)
    {
        if (string.IsNullOrWhiteSpace(url) || !url.StartsWith("https://", StringComparison.Ordinal)) return;
        try
        {
            var psi = new ProcessStartInfo("xdg-open") { UseShellExecute = false };
            psi.ArgumentList.Add(url);
            Process.Start(psi);
        }
        catch { /* sin navegador disponible */ }
    }
}
