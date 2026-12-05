-- Approved option B: retain original card IDs and independent SRS history.
-- No card_state/review_log updates, deletes, sums or timestamp arbitration.
INSERT INTO decks(id,track_id,name,description,source,created_at) SELECT 'ai-graph-optional','ai-eng','Graph và Cypher · tùy chọn','Thuật ngữ và ví dụ cho graph và cypher · tùy chọn.','seed',0 WHERE EXISTS(SELECT 1 FROM tracks WHERE id='ai-eng') ON CONFLICT(id) DO NOTHING;
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_ce7b18b0ea2422d6' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_6f6dfca79f5ed717' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_91da6a480c1e9409' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_1ab07fd14e5d7a03' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_1a36ba27e4fe5323' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_801f0dc94a9d7c6b' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_8586a75e15a5889a' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_d1c2bfdb10d86548' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_2ea0562ad8dbd73c' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_8e9f7f374e8759db' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_c5a7cdfcd6f78f1e' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_0d99c064fa03ff89' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_e906326671537510' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET deck_id='ai-graph-optional' WHERE id='s_da0d3663e16afd53' AND source='seed' AND deck_id='ai-agents-mcp-graph' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-graph-optional');
UPDATE cards SET suspended=1 WHERE id='s_eb5a5b5e4107da91' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_08951f3e63e44eed' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_28f205a930d9e640' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_cadcab21352360c9' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_181b12eb566f5720' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_946f3f572686e671' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_977d42521e28817c' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_6d3535c7e1415498' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_b7f0b0b25d90d003' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_161c1857e5e7726c' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_8feba68d3d037f80' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_857685168ffbbf30' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_f99505014391ab5e' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_0ec53715ee0d76b9' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_74018ec1470bdfb0' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_a781304b9cc096a8' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_929d306876d72520' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_cadcab21352360c9' AND canonical.source='seed');
