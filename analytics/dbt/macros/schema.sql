{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ custom_schema_name | trim if custom_schema_name else target.schema }}
{%- endmacro %}

{% macro attr(key, sql_type='text', json_column='payload') -%}
    cast(
        case when {{ json_column }} -> '{{ key }}' = 'false'::jsonb and '{{ sql_type }}' <> 'boolean'
            then null else {{ json_column }} ->> '{{ key }}'
        end as {{ sql_type }}
    )
{%- endmacro %}
