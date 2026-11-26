with open("MainWindow.axaml.cs", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Añadir la importación de System.Diagnostics y System.IO
content = content.replace(
    "using System.Threading.Tasks;", 
    "using System.Threading.Tasks;\nusing System.Diagnostics;\nusing System.IO;"
)

# 2. Añadir la función IniciarBackend y llamarla en el constructor
constructor_viejo = """        public MainWindow()
        {
            InitializeComponent();
            ConfigManager.Load();
            
            // Quitamos la opacidad al iniciar para evitar que el texto desaparezca
            // this.Opacity = ConfigManager.Current.Opacity; 
            
            LstLogs.ItemsSource = listaLogs;
            ApplyLanguage();
            Task.Run(async () => await UpdateLoop());
        }"""

constructor_nuevo = """        public MainWindow()
        {
            InitializeComponent();
            ConfigManager.Load();
            
            LstLogs.ItemsSource = listaLogs;
            ApplyLanguage();
            
            // Iniciar el motor de Python automáticamente
            IniciarBackend();
            Task.Run(async () => await UpdateLoop());
        }

        private void IniciarBackend()
        {
            Task.Run(() =>
            {
                try
                {
                    // Comprobar si el servidor ya está corriendo
                    var response = client.GetStringAsync($"{apiUrl}/status").Result;
                }
                catch
                {
                    // Si falla, es que está apagado. Lo encendemos.
                    string enginePath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "privacy_guard_engine");
                    if (File.Exists(enginePath))
                    {
                        ProcessStartInfo psi = new ProcessStartInfo
                        {
                            FileName = enginePath,
                            UseShellExecute = false,
                            CreateNoWindow = true
                        };
                        Process.Start(psi);
                        System.Threading.Thread.Sleep(2000); // Esperar a que arranque
                    }
                }
            });
        }"""

content = content.replace(constructor_viejo, constructor_nuevo)

with open("MainWindow.axaml.cs", "w", encoding="utf-8") as f:
    f.write(content)

print("✅ C# configurado para autoiniciar el motor.")
