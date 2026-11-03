-- One statement, one snapshot, booleans only. PG17 profile; uncertainty stops.
WITH system_namespaces AS (
    SELECT oid FROM pg_catalog.pg_namespace
    WHERE nspname IN ('pg_catalog', 'pg_toast', 'information_schema')
), plpgsql_members(classid, objid) AS (
    VALUES
        ('pg_catalog.pg_language'::pg_catalog.regclass::oid,
            (SELECT oid FROM pg_catalog.pg_language WHERE lanname = 'plpgsql')),
        ('pg_catalog.pg_proc'::pg_catalog.regclass::oid,
            pg_catalog.to_regprocedure('pg_catalog.plpgsql_call_handler()')::oid),
        ('pg_catalog.pg_proc'::pg_catalog.regclass::oid,
            pg_catalog.to_regprocedure('pg_catalog.plpgsql_inline_handler(internal)')::oid),
        ('pg_catalog.pg_proc'::pg_catalog.regclass::oid,
            pg_catalog.to_regprocedure('pg_catalog.plpgsql_validator(oid)')::oid)
), namespace_extras AS (
    SELECT oprnamespace AS ns FROM pg_catalog.pg_operator
    UNION ALL SELECT opcnamespace FROM pg_catalog.pg_opclass
    UNION ALL SELECT opfnamespace FROM pg_catalog.pg_opfamily
    UNION ALL SELECT collnamespace FROM pg_catalog.pg_collation
    UNION ALL SELECT connamespace FROM pg_catalog.pg_conversion
    UNION ALL SELECT cfgnamespace FROM pg_catalog.pg_ts_config
    UNION ALL SELECT dictnamespace FROM pg_catalog.pg_ts_dict
    UNION ALL SELECT prsnamespace FROM pg_catalog.pg_ts_parser
    UNION ALL SELECT tmplnamespace FROM pg_catalog.pg_ts_template
    UNION ALL SELECT stxnamespace FROM pg_catalog.pg_statistic_ext
    UNION ALL SELECT connamespace FROM pg_catalog.pg_constraint
), normal_oids AS (
    -- Supplemental FirstNormalObjectId fence, never an exclusion for namespace scans.
    -- Do not exclude extension members: any later/default ambiguity safely stops.
    SELECT oid FROM pg_catalog.pg_class
    UNION ALL SELECT oid FROM pg_catalog.pg_proc
    UNION ALL SELECT oid FROM pg_catalog.pg_type
    UNION ALL SELECT oid FROM pg_catalog.pg_namespace
    UNION ALL SELECT oid FROM pg_catalog.pg_attrdef
    UNION ALL SELECT oid FROM pg_catalog.pg_constraint
    UNION ALL SELECT oid FROM pg_catalog.pg_conversion
    UNION ALL SELECT oid FROM pg_catalog.pg_operator
    UNION ALL SELECT oid FROM pg_catalog.pg_opclass
    UNION ALL SELECT oid FROM pg_catalog.pg_opfamily
    UNION ALL SELECT oid FROM pg_catalog.pg_rewrite
    UNION ALL SELECT oid FROM pg_catalog.pg_trigger
    UNION ALL SELECT oid FROM pg_catalog.pg_collation
    UNION ALL SELECT oid FROM pg_catalog.pg_ts_config
    UNION ALL SELECT oid FROM pg_catalog.pg_ts_dict
    UNION ALL SELECT oid FROM pg_catalog.pg_ts_parser
    UNION ALL SELECT oid FROM pg_catalog.pg_ts_template
    UNION ALL SELECT oid FROM pg_catalog.pg_statistic_ext
    UNION ALL SELECT oid FROM pg_catalog.pg_am
    UNION ALL SELECT oid FROM pg_catalog.pg_language
    UNION ALL SELECT oid FROM pg_catalog.pg_cast
    UNION ALL SELECT oid FROM pg_catalog.pg_transform
    UNION ALL SELECT oid FROM pg_catalog.pg_foreign_data_wrapper
    UNION ALL SELECT oid FROM pg_catalog.pg_foreign_server
    UNION ALL SELECT oid FROM pg_catalog.pg_user_mapping
    UNION ALL SELECT oid FROM pg_catalog.pg_policy
    UNION ALL SELECT oid FROM pg_catalog.pg_default_acl
    UNION ALL SELECT oid FROM pg_catalog.pg_event_trigger
    UNION ALL SELECT oid FROM pg_catalog.pg_extension
    UNION ALL SELECT oid FROM pg_catalog.pg_largeobject_metadata
    UNION ALL SELECT oid FROM pg_catalog.pg_publication
    UNION ALL SELECT oid FROM pg_catalog.pg_publication_namespace
    UNION ALL SELECT oid FROM pg_catalog.pg_publication_rel
    UNION ALL SELECT oid FROM pg_catalog.pg_subscription
)
SELECT
    (pg_catalog.current_database() = 'qa_visual_proto_isolated'
        AND CURRENT_USER = 'qa_visual' AND SESSION_USER = 'qa_visual'
        AND pg_catalog.inet_server_port() = 5432) AS identity_ok,
    (pg_catalog.current_setting('server_version_num')::integer >= 170000
        AND pg_catalog.current_setting('server_version_num')::integer < 180000) AS server_profile_ok,
    (pg_catalog.current_setting('server_encoding') = 'UTF8'
        AND pg_catalog.current_setting('client_encoding') = 'UTF8') AS encoding_ok,
    (pg_catalog.current_setting('search_path') = 'public,pg_catalog'
        AND pg_catalog.current_schemas(true) = ARRAY['public','pg_catalog']::pg_catalog.name[]
        AND pg_catalog.pg_my_temp_schema() = 0) AS search_path_ok,
    (pg_catalog.current_setting('transaction_read_only') = 'off'
        AND pg_catalog.current_setting('default_transaction_read_only') = 'off') AS write_mode_ok,
    (pg_catalog.current_setting('statement_timeout') = '5s'
        AND pg_catalog.current_setting('lock_timeout') = '1s'
        AND pg_catalog.current_setting('idle_in_transaction_session_timeout') = '5s') AS timeouts_ok,
    ((SELECT count(*) FROM pg_catalog.pg_namespace) = 4
        AND EXISTS (SELECT 1 FROM pg_catalog.pg_namespace WHERE oid = 11 AND nspname = 'pg_catalog')
        AND EXISTS (SELECT 1 FROM pg_catalog.pg_namespace WHERE oid = 99 AND nspname = 'pg_toast')
        AND EXISTS (SELECT 1 FROM pg_catalog.pg_namespace WHERE oid = 2200 AND nspname = 'public')
        AND EXISTS (SELECT 1 FROM pg_catalog.pg_namespace WHERE oid < 16384 AND nspname = 'information_schema')) AS default_namespaces_ok,
    EXISTS (SELECT 1 FROM pg_catalog.pg_namespace n JOIN pg_catalog.pg_roles r ON r.oid = n.nspowner
        WHERE n.oid = 2200 AND n.nspname = 'public' AND r.rolname = 'pg_database_owner') AS public_owner_ok,
    (EXISTS (SELECT 1 FROM pg_catalog.pg_language WHERE lanname = 'plpgsql' AND lanpltrusted)
        AND pg_catalog.has_language_privilege(CURRENT_USER, 'plpgsql', 'USAGE')) AS plpgsql_ok,
    (pg_catalog.to_regprocedure('pg_catalog.gen_random_uuid()') IS NOT NULL
        AND pg_catalog.to_regprocedure('pg_catalog.jsonb_typeof(jsonb)') IS NOT NULL
        AND pg_catalog.to_regprocedure('pg_catalog.jsonb_array_length(jsonb)') IS NOT NULL
        AND pg_catalog.to_regprocedure('pg_catalog.jsonb_array_elements(jsonb)') IS NOT NULL
        AND pg_catalog.to_regprocedure('pg_catalog.scale(numeric)') IS NOT NULL
        AND pg_catalog.to_regprocedure('pg_catalog.clock_timestamp()') IS NOT NULL) AS core_functions_ok,
    (pg_catalog.has_database_privilege(CURRENT_USER, pg_catalog.current_database(), 'CONNECT')
        AND pg_catalog.has_database_privilege(CURRENT_USER, pg_catalog.current_database(), 'CREATE')
        AND pg_catalog.has_schema_privilege(CURRENT_USER, 'public', 'USAGE')
        AND pg_catalog.has_schema_privilege(CURRENT_USER, 'public', 'CREATE')) AS create_privileges_ok,
    EXISTS (SELECT 1 FROM pg_catalog.pg_class WHERE relname = 'alembic_version') AS version_present,
    EXISTS (SELECT 1 FROM pg_catalog.pg_class WHERE relnamespace NOT IN (SELECT oid FROM system_namespaces)) AS relations_present,
    EXISTS (SELECT 1 FROM pg_catalog.pg_proc WHERE pronamespace NOT IN (SELECT oid FROM system_namespaces)) AS routines_present,
    EXISTS (SELECT 1 FROM pg_catalog.pg_type WHERE typnamespace NOT IN (SELECT oid FROM system_namespaces)) AS types_present,
    EXISTS (SELECT 1 FROM namespace_extras WHERE ns NOT IN (SELECT oid FROM system_namespaces)) AS namespace_extras_present,
    EXISTS (SELECT 1 FROM pg_catalog.pg_namespace WHERE nspname NOT IN ('pg_catalog','pg_toast','information_schema','public')) AS unexpected_schemas_present,
    ((SELECT count(*) FROM pg_catalog.pg_extension) <> 1
        OR NOT EXISTS (SELECT 1 FROM pg_catalog.pg_extension e JOIN pg_catalog.pg_namespace n ON n.oid = e.extnamespace
            WHERE e.extname = 'plpgsql' AND e.extversion = '1.0' AND NOT e.extrelocatable
                AND n.nspname = 'pg_catalog' AND e.extconfig IS NULL AND e.extcondition IS NULL)
        OR (SELECT count(*) FROM pg_catalog.pg_depend d JOIN pg_catalog.pg_extension e ON e.oid = d.refobjid
            WHERE d.refclassid = 'pg_catalog.pg_extension'::pg_catalog.regclass AND d.deptype = 'e' AND e.extname = 'plpgsql') <> 4
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_depend d JOIN pg_catalog.pg_extension e ON e.oid = d.refobjid
            WHERE d.refclassid = 'pg_catalog.pg_extension'::pg_catalog.regclass AND d.deptype = 'e' AND e.extname = 'plpgsql'
                AND NOT EXISTS (SELECT 1 FROM plpgsql_members m
                    WHERE d.objsubid = 0 AND d.classid = m.classid AND d.objid = m.objid))) AS extensions_ambiguous,
    ((SELECT count(*) FROM pg_catalog.pg_language) <> 4
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_language WHERE lanname NOT IN ('internal','c','sql','plpgsql'))) AS languages_ambiguous,
    (EXISTS (SELECT 1 FROM pg_catalog.pg_foreign_data_wrapper)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_foreign_server)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_user_mapping)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_event_trigger)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_default_acl)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_largeobject_metadata)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_publication)
        OR EXISTS (SELECT 1 FROM pg_catalog.pg_subscription s WHERE s.subdbid =
            (SELECT d.oid FROM pg_catalog.pg_database d WHERE d.datname = pg_catalog.current_database()))) AS global_objects_present,
    EXISTS (SELECT 1 FROM normal_oids WHERE oid >= 16384) AS normal_oid_objects_present,
    EXISTS (SELECT 1 FROM pg_catalog.pg_depend WHERE objid >= 16384) AS normal_dependencies_present;
