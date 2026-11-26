using System;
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
}