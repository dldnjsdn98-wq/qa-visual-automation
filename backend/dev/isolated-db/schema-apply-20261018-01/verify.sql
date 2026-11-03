-- One precommit verification statement, booleans only, same owned transaction.
WITH expected_triggers(trigger_name,table_name,function_name,type_mask,deferred) AS (
    VALUES ('trg_phase3_profiles_immutable','ocr_profiles','phase3_reject_mutation',27,false),
        ('trg_phase3_runs_guard','verification_runs','phase3_guard_run',27,false),
        ('trg_phase3_expected_immutable','verification_expected_items','phase3_reject_mutation',27,false),
        ('trg_phase3_jobs_guard','verification_jobs','phase3_guard_job',27,false),
        ('trg_phase3_attempts_guard','verification_attempts','phase3_guard_attempt',27,false),
        ('trg_phase3_ocr_results_immutable','ocr_results','phase3_reject_mutation',27,false),
        ('trg_phase3_regions_immutable','ocr_regions','phase3_reject_mutation',27,false),
        ('trg_phase3_verification_results_immutable','verification_results','phase3_reject_mutation',27,false),
        ('trg_phase3_items_immutable','verification_items','phase3_reject_mutation',27,false),
        ('trg_phase3_items_insert','verification_items','phase3_guard_item_insert',7,false),
        ('ctr_phase3_runs','verification_runs','phase3_check_lifecycle',21,true),
        ('ctr_phase3_expected','verification_expected_items','phase3_check_lifecycle',5,true),
        ('ctr_phase3_jobs','verification_jobs','phase3_check_lifecycle',21,true),
        ('ctr_phase3_attempts','verification_attempts','phase3_check_lifecycle',21,true),
        ('ctr_phase3_ocr_results','ocr_results','phase3_check_lifecycle',5,true),
        ('ctr_phase3_regions','ocr_regions','phase3_check_lifecycle',5,true),
        ('ctr_phase3_verification_results','verification_results','phase3_check_lifecycle',5,true),
        ('ctr_phase3_items','verification_items','phase3_check_lifecycle',5,true)
), actual_triggers AS (
    SELECT t.*, c.relname AS table_name, p.proname AS function_name,
        p.pronamespace AS function_namespace
    FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid
    JOIN pg_catalog.pg_proc p ON p.oid=t.tgfoid
    WHERE c.relnamespace=2200 AND NOT t.tgisinternal
), expected_functions(signature,return_type,language_name) AS (
    VALUES ('public.phase3_valid_polygon(jsonb,integer,integer)','boolean','plpgsql'),
        ('public.phase3_reject_mutation()','trigger','plpgsql'),('public.phase3_guard_run()','trigger','plpgsql'),
        ('public.phase3_guard_job()','trigger','plpgsql'),('public.phase3_guard_attempt()','trigger','plpgsql'),
        ('public.phase3_round_half_even_6(numeric)','numeric','sql'),
        ('public.phase3_guard_item_insert()','trigger','plpgsql'),('public.phase3_check_lifecycle()','trigger','plpgsql')
), expected_fks(table_name,constraint_name,target_table,deferred,key_count) AS (
    VALUES ('verification_runs','fk_verification_runs_ocr_result','ocr_results',true,3),
        ('verification_runs','fk_verification_runs_verification_result','verification_results',true,3),
        ('upload_receipts','fk_upload_receipts_completed_identity','screenshots',true,3),
        ('upload_receipts','fk_upload_receipts_project','projects',false,1),
        ('upload_receipts','fk_upload_receipts_project_screenshot','screenshots',false,2),
        ('verification_items','fk_verification_items_region','ocr_regions',false,4)
)
SELECT
    ((SELECT count(*) FROM public.alembic_version)=1 AND
        NOT EXISTS(SELECT 1 FROM public.alembic_version WHERE version_num IS DISTINCT FROM '0004_phase3_ocr_verification')) AS revision_ok,
    ((SELECT array_agg(c.relname::text ORDER BY c.relname::text COLLATE "C") FROM pg_catalog.pg_class c
        WHERE c.relnamespace=2200 AND c.relkind IN ('r','p')) = ARRAY['alembic_version','builds','categories','locales','ocr_profiles','ocr_regions','ocr_results','projects','screenshots','situation_expected_strings','situations','string_entries','string_keys','upload_receipts','verification_attempts','verification_expected_items','verification_items','verification_jobs','verification_results','verification_runs']::text[]) AS tables_ok,
    NOT EXISTS(SELECT 1 FROM pg_catalog.pg_class WHERE relnamespace=2200 AND relkind NOT IN ('r','i')) AS relation_kinds_ok,
    ((SELECT count(*) FROM pg_catalog.pg_proc WHERE pronamespace=2200)=8 AND
        NOT EXISTS(SELECT 1 FROM expected_functions e WHERE NOT EXISTS(
            SELECT 1 FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_language l ON l.oid=p.prolang
            WHERE p.oid=pg_catalog.to_regprocedure(e.signature) AND p.pronamespace=2200
            AND p.prokind='f' AND p.prorettype=pg_catalog.to_regtype(e.return_type) AND l.lanname=e.language_name))) AS functions_ok,
    ((SELECT count(*) FROM actual_triggers)=18 AND
        NOT EXISTS(SELECT 1 FROM expected_triggers e WHERE NOT EXISTS(
            SELECT 1 FROM actual_triggers t WHERE t.tgname=e.trigger_name AND t.table_name=e.table_name
            AND t.function_name=e.function_name AND t.function_namespace=2200
            AND t.tgtype=e.type_mask AND t.tgenabled='O'
            AND t.tgdeferrable=e.deferred AND t.tginitdeferred=e.deferred
            AND (t.tgconstraint<>0)=e.deferred))) AS triggers_ok,
    NOT EXISTS(SELECT 1 FROM expected_fks e WHERE NOT EXISTS(
        SELECT 1 FROM pg_catalog.pg_constraint c WHERE c.conname=e.constraint_name
        AND c.conrelid=pg_catalog.to_regclass('public.'||e.table_name)
        AND c.confrelid=pg_catalog.to_regclass('public.'||e.target_table)
        AND c.contype='f' AND c.confdeltype='r' AND c.convalidated
        AND c.condeferrable=e.deferred AND c.condeferred=e.deferred
        AND pg_catalog.cardinality(c.conkey)=e.key_count
        AND pg_catalog.cardinality(c.confkey)=e.key_count)) AS key_fks_ok,
    (EXISTS(SELECT 1 FROM pg_catalog.pg_constraint WHERE conrelid='public.screenshots'::pg_catalog.regclass
        AND conname='ck_screenshot_source_client_upload' AND contype='c' AND convalidated)
        AND NOT EXISTS(SELECT 1 FROM pg_catalog.pg_constraint WHERE conrelid='public.screenshots'::pg_catalog.regclass AND conname='ck_screenshot_phase1')
        AND NOT EXISTS(SELECT 1 FROM pg_catalog.pg_constraint c JOIN pg_catalog.pg_namespace n ON n.oid=c.connamespace
            WHERE n.nspname='public' AND NOT c.convalidated)) AS constraints_ok,
    ((SELECT count(*) FROM pg_catalog.pg_namespace)=4 AND NOT EXISTS(
        SELECT 1 FROM pg_catalog.pg_namespace WHERE nspname NOT IN ('pg_catalog','pg_toast','information_schema','public'))) AS namespaces_ok,
    (pg_catalog.current_database()='qa_visual_proto_isolated' AND CURRENT_USER='qa_visual' AND SESSION_USER='qa_visual'
        AND pg_catalog.inet_server_port()=5432 AND pg_catalog.current_setting('server_encoding')='UTF8'
        AND pg_catalog.current_setting('client_encoding')='UTF8'
        AND pg_catalog.current_setting('search_path')='public,pg_catalog'
        AND pg_catalog.current_schemas(true)=ARRAY['public','pg_catalog']::pg_catalog.name[]
        AND pg_catalog.current_setting('transaction_read_only')='off'
        AND pg_catalog.current_setting('statement_timeout')='5s'
        AND pg_catalog.current_setting('lock_timeout')='1s') AS target_profile_ok;
