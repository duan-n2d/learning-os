// Native Microsoft Kusto.Language parse/bind only. No cluster or data-query execution.
using System.Text.Json;
using Kusto.Language;
using Kusto.Language.Symbols;

var cases = JsonSerializer.Deserialize<List<QueryCase>>(File.ReadAllText(args[0]))!;
var globals = GlobalState.Default.WithDatabase(new DatabaseSymbol("Review",
    new TableSymbol("Events", "(Timestamp:datetime,Level:string,Source:string,Message:string)"),
    new TableSymbol("Devices", "(Timestamp:datetime,DeviceId:string,Temp:real)"),
    new TableSymbol("Telemetry", "(Timestamp:datetime,Temp:real)"),
    new TableSymbol("Sales", "(Category:string,Amount:real,Qty:long,Price:real)"),
    new TableSymbol("Orders", "(OrderDate:datetime,CustomerId:string,Amount:real)"),
    new TableSymbol("Customers", "(CustomerId:string,Country:string)")));
var output = cases.Select(c => {
    var code = KustoCode.ParseAndAnalyze(c.Query, globals);
    var diagnostics = code.GetDiagnostics().Select(d => new {
        d.Code, d.Severity, d.Message, d.Start, d.Length
    }).ToArray();
    var errors = diagnostics.Count(d => d.Severity.Equals("Error", StringComparison.OrdinalIgnoreCase));
    return new { c.Name, c.Source, c.Query, c.ExpectErrors, Errors = errors,
        Passed = c.ExpectErrors ? errors > 0 : errors == 0, Diagnostics = diagnostics };
}).ToArray();
File.WriteAllText(args[1], JsonSerializer.Serialize(new {
    Scope = "Official Microsoft Kusto.Language parse and semantic binding with declared table symbols;not data execution",
    AssemblyVersion = typeof(KustoCode).Assembly.GetName().Version!.ToString(),
    AssemblyPath = typeof(KustoCode).Assembly.Location,
    Passed = output.All(x => x.Passed), Cases = output,
    KustoClusterExecuted = false, FabricExecuted = false
}, new JsonSerializerOptions { WriteIndented = true }));
return output.All(x => x.Passed) ? 0 : 1;

record QueryCase(string Name, string Source, string Query, bool ExpectErrors);
