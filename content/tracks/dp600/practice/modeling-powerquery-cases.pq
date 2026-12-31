// Reviewer fixture only: all tables are local literals, no external data sources.
let
    Source = #table(
        type table [CustomerID = text, UpdatedAt = datetime, SourceVersion = Int64.Type, Amount = number],
        {{"C1", #datetime(2026, 1, 1, 10, 0, 0), 1, 10},
         {"C1", #datetime(2026, 1, 1, 11, 0, 0), 2, 12},
         {"C3", #datetime(2026, 1, 1, 11, 0, 0), 1, 5},
         {"missing", #datetime(2026, 1, 1, 11, 0, 0), 1, 2}}),
    BufferedLatest = Table.Distinct(
        Table.Buffer(Table.Sort(Source, {{"UpdatedAt", Order.Descending}, {"SourceVersion", Order.Descending}})),
        {"CustomerID"}),
    GroupedLatest = Table.Group(Source, {"CustomerID"},
        {{"Latest", each Table.First(Table.Sort(_, {{"UpdatedAt", Order.Descending}, {"SourceVersion", Order.Descending}})), type record}}),
    Latest = Table.FromRecords(GroupedLatest[Latest]),
    BadDimension = #table(type table [CustomerID = text, Country = text], {{"C1", "VN"}, {"C1", "DE"}, {"C3", "VN"}}),
    Nested = Table.NestedJoin(Latest, {"CustomerID"}, BadDimension, {"CustomerID"}, "Customer", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Nested, "Customer", {"Country"}),
    Anti = Table.NestedJoin(Latest, {"CustomerID"}, BadDimension, {"CustomerID"}, "Customer", JoinKind.LeftAnti),
    Wide = #table(type table [Product = text, Jan = nullable number, Feb = nullable number], {{"A", 10, null}}),
    Long = Table.UnpivotOtherColumns(Wide, {"Product"}, "Month", "Sales"),
    Append = Table.Combine({#table({"CustomerID", "Amount"}, {{"C1", 12}}), #table({"Country", "CustomerID"}, {{"VN", "C3"}})}),
    CountryRows = #table(type table [CustomerID = text, Country = nullable text], {{"C1", "VN"}, {"C2", null}}),
    UngroupedFill = Table.FillDown(CountryRows, {"Country"}),
    GroupedFill = Table.Combine(Table.Group(CountryRows, {"CustomerID"}, {{"Rows", each Table.FillDown(_, {"Country"})}})[Rows]),
    BadNumbers = Table.TransformColumnTypes(#table({"Amount"}, {{"12.00"}, {"bad"}}), {{"Amount", type number}}, "en-US"),
    Case = (name as text, actual as any, expected as any) as record => [
        Test = name,
        Actual = if actual = null then "<null>" else Text.From(actual, "en-US"),
        Expected = if expected = null then "<null>" else Text.From(expected, "en-US"),
        Passed = actual = expected],
    Output = Table.FromRecords({
        Case("buffered-sorted-distinct-latest", BufferedLatest{[CustomerID = "C1"]}[Amount], 12),
        Case("grouped-version-latest-total", List.Sum(Latest[Amount]), 19),
        Case("expand-duplicate-dimension-inflates-total", List.Sum(Expanded[Amount]), 31),
        Case("left-anti-unmatched-customer", Anti{0}[CustomerID], "missing"),
        Case("unpivot-null-value-row-count", Table.RowCount(Long), 1),
        Case("append-aligns-by-column-name", Append{1}[CustomerID], "C3"),
        Case("append-missing-column-is-null", Append{1}[Amount], null),
        Case("fill-down-crosses-customer-boundary", UngroupedFill{[CustomerID = "C2"]}[Country], "VN"),
        Case("group-scoped-fill-keeps-unknown", GroupedFill{[CustomerID = "C2"]}[Country], null),
        Case("culture-specific-number", Number.FromText("1,200.50", "en-US"), 1200.5),
        Case("invalid-number-is-cell-error", Table.RowCount(Table.SelectRowsWithErrors(BadNumbers, {"Amount"})), 1),
        Case("all-null-sum-is-not-zero", List.Sum({null, null}), null)
    })
in
    Output
