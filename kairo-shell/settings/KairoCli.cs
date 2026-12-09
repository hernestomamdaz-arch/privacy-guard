using System.Diagnostics;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace KairoSettings;

public record PluginInfo(string Nombre, bool Activo, string Descripcion, string Lugar, string? Error)
{
    public string Detalle => Error ?? $"[{Lugar}] {Descripcion}";
}

/// <summary>
/// Puente con la herramienta `kairo` (Rust). La app de ajustes nunca escribe
/// kairo.toml directamente: así se conservan los comentarios del archivo y
/// Rust valida cada valor antes de guardarlo.
/// </summary>
public static class KairoCli
{
    public record Resultado(bool Ok, string Salida, string Error);

    public static async Task<Resultado> EjecutarAsync(params string[] args)
    {
        var psi = new ProcessStartInfo("kairo")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        foreach (var a in args) psi.ArgumentList.Add(a);

        try
        {
            using var p = Process.Start(psi)!;
            var salida = p.StandardOutput.ReadToEndAsync();
            var error = p.StandardError.ReadToEndAsync();
            await p.WaitForExitAsync();
            return new Resultado(p.ExitCode == 0, await salida, (await error).Trim());
        }
        catch (Exception e)
        {
            return new Resultado(false, "", $"No se encontró el comando `kairo` ({e.Message}). ¿Está instalado?");
        }
    }

    /// <summary>Configuración efectiva completa (con valores por defecto).</summary>
    public static async Task<JsonObject?> LeerConfigAsync()
    {
        var r = await EjecutarAsync("config", "json");
        if (!r.Ok) throw new InvalidOperationException(r.Error);
        return JsonNode.Parse(r.Salida) as JsonObject;
    }

    /// <summary>Guarda un valor. `valor` usa sintaxis TOML para números, booleanos y listas.</summary>
    public static Task<Resultado> PonerAsync(string clave, string valor) =>
        EjecutarAsync("config", "set", clave, valor);

    public static async Task<List<PluginInfo>> ListarPluginsAsync()
    {
        var r = await EjecutarAsync("plugin", "list", "--json");
        if (!r.Ok) return [];
        var opciones = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
        return JsonSerializer.Deserialize<List<PluginInfo>>(r.Salida, opciones) ?? [];
    }

    /// <summary>Convierte una lista a sintaxis TOML: ["a", "b"].</summary>
    public static string ListaToml(IEnumerable<string> elementos) =>
        "[" + string.Join(", ", elementos.Select(e => TextoToml(e.Trim()))) + "]";

    /// <summary>Convierte texto a cadena TOML con comillas (evita que "true" o "12" cambien de tipo).</summary>
    public static string TextoToml(string s) =>
        JsonSerializer.Serialize(s, new JsonSerializerOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping });
}
