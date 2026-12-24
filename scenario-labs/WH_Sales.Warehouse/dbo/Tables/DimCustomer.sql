CREATE TABLE [dbo].[DimCustomer] (
    [CustomerID]   INT                                                                      NULL,
    [CustomerName] VARCHAR (100)                                                            NULL,
    [Email]        VARCHAR (200) MASKED WITH (FUNCTION = 'email()')                         NULL,
    [CardNumber]   VARCHAR (19) MASKED WITH (FUNCTION = 'partial(0, "XXXX-XXXX-XXXX-", 4)') NULL,
    [Region]       VARCHAR (20)                                                             NULL
);


GO