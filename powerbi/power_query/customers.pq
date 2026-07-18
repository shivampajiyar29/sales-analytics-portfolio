// =============================================================================
// customers.pq -- Power Query M script for the Customers dimension table
//
// HOW TO USE: In Power BI Desktop, Get Data > PostgreSQL database > enter
// server (localhost) and database (sales_analytics) > when the Navigator
// opens, instead of clicking a table, click "Transform Data" to open Power
// Query Editor, then use the Advanced Editor (Home > Advanced Editor) and
// paste this script in, replacing whatever is there.
//
// Alternative: connect via Navigator directly to globalmart.customers, then
// just verify column types match what's below (Power BI usually infers them
// correctly from PostgreSQL's schema, but confirm rather than assume --
// this project's history includes a real bug from an unverified type
// assumption, see docs/data_lineage.md).
// =============================================================================
let
    Source = PostgreSQL.Database("localhost", "sales_analytics"),
    globalmart_customers = Source{[Schema="globalmart",Item="customers"]}[Data],

    // Explicit type enforcement -- don't rely on auto-detection. customer_id
    // is a natural key (verified clean in Step 4) and must stay text, not be
    // auto-converted to a number even though some values look numeric-ish.
    ChangedType = Table.TransformColumnTypes(globalmart_customers, {
        {"customer_id", type text},
        {"customer_name", type text},
        {"segment", type text}
    })
in
    ChangedType
