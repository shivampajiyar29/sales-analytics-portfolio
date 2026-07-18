// =============================================================================
// orders.pq -- Power Query M script for the Orders fact table
//
// This is the largest table (51,290 rows) and the center of the star schema.
// order_date is deliberately kept as a plain date column here -- the
// relationship to a dedicated Date dimension table (date_table_dax.txt in
// this same folder) is what enables time-intelligence DAX functions, not
// this column being used directly in SAMEPERIODLASTYEAR() etc.
// =============================================================================
let
    Source = PostgreSQL.Database("localhost", "sales_analytics"),
    globalmart_orders = Source{[Schema="globalmart",Item="orders"]}[Data],

    ChangedType = Table.TransformColumnTypes(globalmart_orders, {
        {"order_line_id", Int64.Type},
        {"order_id", type text},
        {"order_date", type date},
        {"ship_date", type date},
        {"ship_mode", type text},
        {"customer_id", type text},
        {"product_key", Int64.Type},
        {"region_key", Int64.Type},
        {"postal_code", type text},
        {"sales", type number},
        {"quantity", Int64.Type},
        {"discount", type number},
        {"profit", type number},
        {"shipping_cost", type number},
        {"order_priority", type text}
    }),

    // Discount bracket as a calculated column here (not a measure), since
    // it's used as a slicer/axis field, matching the bucketing logic already
    // validated in sql/queries/02_sales/sales_queries.sql (SALES-02) and
    // python/scripts/eda_visualizations.py::chart_discount_vs_margin().
    // Defining it once here (not per-visual) keeps it consistent everywhere
    // it's used in the report.
    AddDiscountBracket = Table.AddColumn(ChangedType, "discount_bracket", each
        if [discount] = 0 then "No Discount"
        else if [discount] <= 0.10 then "1-10%"
        else if [discount] <= 0.20 then "11-20%"
        else if [discount] <= 0.30 then "21-30%"
        else "30%+", type text)
in
    AddDiscountBracket
