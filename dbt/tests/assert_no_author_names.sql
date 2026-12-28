-- People's names are never collected.
select table_name, column_name from information_schema.columns where column_name ~* 'author_name|raw_author|orcid|display_name'
