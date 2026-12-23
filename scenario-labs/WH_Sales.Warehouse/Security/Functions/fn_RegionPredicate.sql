CREATE FUNCTION Security.fn_RegionPredicate(@Region AS VARCHAR(20))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS fn_result
    FROM dbo.UserRegion AS ur
    WHERE ur.Region = @Region
      AND ur.UserEmail = SUSER_SNAME();

GO