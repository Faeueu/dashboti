-- ============================================================
-- dashboti — Políticas de acesso (RLS) para a chave anon
-- ============================================================
-- 
-- O Supabase ativa RLS por padrão em todas as tabelas.
-- O app dashboti usa a chave anon para operar, então precisamos
-- criar policies que permitam leitura e escrita.
--
-- OPÇÃO A: Desabilitar RLS (mais simples para app interno)
-- ============================================================

ALTER TABLE lojas DISABLE ROW LEVEL SECURITY;
ALTER TABLE consultoras DISABLE ROW LEVEL SECURITY;
ALTER TABLE realizados DISABLE ROW LEVEL SECURITY;
ALTER TABLE metas DISABLE ROW LEVEL SECURITY;

-- ============================================================
-- OPÇÃO B: Manter RLS ativo com policies permissivas
-- (descomentar abaixo se preferir manter RLS)
-- ============================================================

-- -- Lojas: leitura e escrita para todos
-- CREATE POLICY "lojas_select" ON lojas FOR SELECT USING (true);
-- CREATE POLICY "lojas_insert" ON lojas FOR INSERT WITH CHECK (true);
-- CREATE POLICY "lojas_update" ON lojas FOR UPDATE USING (true);
-- 
-- -- Consultoras: leitura e escrita para todos
-- CREATE POLICY "consultoras_select" ON consultoras FOR SELECT USING (true);
-- CREATE POLICY "consultoras_insert" ON consultoras FOR INSERT WITH CHECK (true);
-- CREATE POLICY "consultoras_update" ON consultoras FOR UPDATE USING (true);
-- 
-- -- Realizados: leitura e escrita para todos
-- CREATE POLICY "realizados_select" ON realizados FOR SELECT USING (true);
-- CREATE POLICY "realizados_insert" ON realizados FOR INSERT WITH CHECK (true);
-- CREATE POLICY "realizados_update" ON realizados FOR UPDATE USING (true);
-- 
-- -- Metas: leitura e escrita para todos
-- CREATE POLICY "metas_select" ON metas FOR SELECT USING (true);
-- CREATE POLICY "metas_insert" ON metas FOR INSERT WITH CHECK (true);
-- CREATE POLICY "metas_update" ON metas FOR UPDATE USING (true);
