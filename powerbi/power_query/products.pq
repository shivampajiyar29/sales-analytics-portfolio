// =============================================================================
// products.pq -- Power Query M script for the Products dimension table
//
// IMPORTANT: product_key is the SURROGATE key (see docs/data_lineage.md and
// docs/architecture/erd.md, Finding 9) -- it must be the join key used in
// the orders relationship, NOT product_id (which is intentionally reused
// across different products in the source data and is not unique).
// =============================================================================
let
    Source = PostgreSQL.Database("localhost", "sales_analytics"),
    globalmart_products = Source{[Schema="globalmart",Item="products"]}[Data],

    ChangedType = Table.TransformColumnTypes(globalmart_products, {
        {"product_key", Int64.Type},
        {"product_id", type text},
        {"category", type text},
        {"sub_category", type text},
        {"product_name", type text}
    })
in
    ChangedType
