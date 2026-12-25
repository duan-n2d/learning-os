// Native M reference operations on literal data;not a Power BI service refresh policy.
let
    Source = #table(type table [Id = Int64.Type, OrderDate = datetime, Amount = number], {
        {1, #datetime(2026, 1, 1, 0, 0, 0), 10},
        {2, #datetime(2026, 1, 2, 0, 0, 0), 20},
        {3, #datetime(2026, 1, 3, 0, 0, 0), 30},
        {4, #datetime(2026, 1, 2, 12, 0, 0), 40}}),
    Window = (first as datetime, last as datetime) => Table.SelectRows(Source, each [OrderDate] >= first and [OrderDate] < last),
    Inclusive = (first as datetime, last as datetime) => Table.SelectRows(Source, each [OrderDate] >= first and [OrderDate] <= last),
    Start = #datetime(2026, 1, 1, 0, 0, 0),
    Middle = #datetime(2026, 1, 2, 0, 0, 0),
    Next = #datetime(2026, 1, 3, 0, 0, 0),
    End = #datetime(2026, 1, 4, 0, 0, 0),
    HalfOpen = Table.Combine({Window(Start, Middle), Window(Middle, Next), Window(Next, End)}),
    BothInclusive = Table.Combine({Inclusive(Start, Middle), Inclusive(Middle, Next), Inclusive(Next, End)}),
    // A deliberately unrefreshed old partition remains stored after the source row moves.
    OldPartition = #table(type table [Id = Int64.Type, OrderDate = datetime, Amount = number], {{1, Start, 10}}),
    MovedSource = #table(type table [Id = Int64.Type, OrderDate = datetime, Amount = number], {{1, Middle, 12}}),
    NewPartition = Table.SelectRows(MovedSource, each [OrderDate] >= Middle and [OrderDate] < Next),
    MovedStored = Table.Combine({OldPartition, NewPartition}),
    LateUpdated = #table(type table [Id = Int64.Type, OrderDate = datetime, Amount = number], {{1, Start, 15}}),
    LateRefresh = Table.SelectRows(LateUpdated, each [OrderDate] >= Next and [OrderDate] < End),
    EmptyDeletedSource = Table.FirstN(Source, 0),
    AfterRecentRefreshOnly = Table.Combine({OldPartition, EmptyDeletedSource}),
    Sales = #table(type table [Category = text, Customer = text, Amount = number], {{"A", "C1", 5}, {"A", "C1", 7}, {"B", "C2", 30}}),
    SharedCustomer = #table(type table [Category = text, Customer = text], {{"A", "C1"}, {"B", "C1"}, {"B", "C2"}}),
    DistinctByCategory = Table.Group(SharedCustomer, {"Category"}, {{"Customers", each List.Count(List.Distinct([Customer])), Int64.Type}}),
    Averages = Table.Group(Sales, {"Category"}, {{"Mean", each List.Average([Amount]), type number}}),
    Case = (name as text, actual as number, expected as number) => [Test = name, Actual = actual, Expected = expected, Passed = actual = expected],
    Output = Table.FromRecords({
        Case("half-open-partitions-cover-source-once", Table.RowCount(HalfOpen), 4),
        Case("half-open-id-count-is-unique", List.Count(List.Distinct(HalfOpen[Id])), 4),
        Case("inclusive-both-ends-duplicates-boundaries", Table.RowCount(BothInclusive), 6),
        Case("moving-date-leaves-two-copies", Table.RowCount(MovedStored), 2),
        Case("moving-date-stale-plus-new-total", List.Sum(MovedStored[Amount]), 22),
        Case("late-update-outside-window-is-not-selected", Table.RowCount(LateRefresh), 0),
        Case("hard-delete-not-seen-by-recent-only-refresh", Table.RowCount(AfterRecentRefreshOnly), 1),
        Case("distinct-counts-per-category-sum", List.Sum(DistinctByCategory[Customers]), 3),
        Case("distinct-count-of-union", List.Count(List.Distinct(SharedCustomer[Customer])), 2),
        Case("unweighted-average-of-means", List.Average(Averages[Mean]), 18),
        Case("actual-overall-average", List.Average(Sales[Amount]), 14)
    })
in
    Output
