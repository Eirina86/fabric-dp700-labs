CREATE SECURITY POLICY [Security].[RegionFilter]
    ADD FILTER PREDICATE [Security].[fn_RegionPredicate]([Region]) ON [dbo].[FactSales]
    WITH (STATE = OFF);


GO