using System;
using System.IO;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

namespace PrivacyGuardUI
{
    // Modelos del contrato de la API (docs/API.md). Mismos nombres que el motor Rust.
    public class EstadoMotor
    {
        public bool Active { get; set; }
        public int Threats { get; set; }
        public string Engine { get; set; } = "";
        public string Version { get; set; } = "";
    }

    public class ArchivoCuarentena
    {
        public string File { get; set; } = "";
        public string Original_Path { get; set; } = "";
        public string Reason { get; set; } = "";
        public string Sha256 { get; set; } = "";
    }

    public class RespuestaAccion
    {
        public bool Success { get; set; }
        public string? Error { get; set; }
        public string? Restored_To { get; set; }
    }

    public static class ApiClient
    {
        public const string BaseUrl = "http://127.0.0.1:5000/api";
        private static readonly HttpClient http = new HttpClient { Timeout = TimeSpan.FromSeconds(15) };
        private static readonly JsonSerializerOptions json = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };

        public static string CarpetaDatos =>
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                         OperatingSystem.IsWindows() ? "PrivacyGuard" : "privacy_guard");

        private static string Token()
        {
            try
            {
                string ruta = Path.Combine(CarpetaDatos, "api_token");
                return File.Exists(ruta) ? File.ReadAllText(ruta).Trim() : "";
            }
            catch { return ""; }
        }

        private static async Task<T?> Get<T>(string ruta) =>
            JsonSerializer.Deserialize<T>(await http.GetStringAsync(BaseUrl + ruta), json);

        private static async Task<RespuestaAccion> Post(string ruta, object cuerpo)
        {
            var req = new HttpRequestMessage(HttpMethod.Post, BaseUrl + ruta)
            {
                Content = new StringContent(JsonSerializer.Serialize(cuerpo), Encoding.UTF8, "application/json")
            };
            req.Headers.Add("X-PG-Token", Token());
            var resp = await http.SendAsync(req);
            var r = JsonSerializer.Deserialize<RespuestaAccion>(await resp.Content.ReadAsStringAsync(), json) ?? new RespuestaAccion();
            if (!resp.IsSuccessStatusCode && r.Error == null) r.Error = $"HTTP {(int)resp.StatusCode}";
            return r;
        }

        public static Task<EstadoMotor?> Estado() => Get<EstadoMotor>("/status");
        public static Task<LogEvento[]?> Logs(int limite = 50) => Get<LogEvento[]>($"/logs?limit={limite}");
        public static Task<ArchivoCuarentena[]?> Cuarentena() => Get<ArchivoCuarentena[]>("/quarantine");
        public static Task<string[]?> Reglas() => Get<string[]>("/rules");
        public static Task<RespuestaAccion> Toggle(string accion) => Post("/toggle", new { action = accion });
        public static Task<RespuestaAccion> Restaurar(string file) => Post("/quarantine/restore", new { file });
        public static Task<RespuestaAccion> Borrar(string file) => Post("/quarantine/delete", new { file });
    }
}
