// =============================================================================
// regions.pq -- Power Query M script for the Regions dimension table
//
// IMPORTANT: region_key is the surrogate key (see docs/architecture/erd.md,
// Finding 10) -- country does NOT uniquely determine region/market in this
// data (Austria and Mongolia each have two valid combinations), so do not
// attempt to "simplify" this table by deduplicating on country alone.
// =============================================================================
let
    Source = PostgreSQL.Database("localhost", "sales_analytics"),
    globalmart_regions = Source{[Schema="globalmart",Item="regions"]}[Data],

    ChangedType = Table.TransformColumnTypes(globalmart_regions, {
        {"region_key", Int64.Type},
        {"country", type text},
        {"state", type text},
        {"city", type text},
        {"region", type text},
        {"market", type text}
    })
in
    ChangedType
