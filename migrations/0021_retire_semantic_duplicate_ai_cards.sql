-- Retire nine reviewed semantic duplicate AI cards without deleting SRS history.
UPDATE cards SET deck_id='ai-rag-data' WHERE id='s_c0a3fa2b2255fac4' AND source='seed' AND deck_id='ai-llm-rag' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-rag-data');
UPDATE cards SET deck_id='ai-rag-data' WHERE id='s_0cbf92e693d113e4' AND source='seed' AND deck_id='ai-llm-rag' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-rag-data');
UPDATE cards SET deck_id='ai-safety-ethics' WHERE id='s_4a638355c48d0ed6' AND source='seed' AND deck_id='ai-llm-rag' AND EXISTS(SELECT 1 FROM decks WHERE id='ai-safety-ethics');
UPDATE cards SET suspended=1 WHERE id='s_53155c2683571cb2' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_b9a13470ece45141' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_b394c7eea1644304' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_05bf75b455f50637' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_b7f2eadd23188bd6' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_857685168ffbbf30' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_c1c1b7dd3ecf9b6d' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_69eb1ea6625ec22c' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_66267657082a920d' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_5914ad46dd6835c6' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_53aaf9b353f1cb18' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_c83869a559b1f914' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_40a7e0bb57760152' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_77fbda1fe1735487' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_a7c2a53c30ab3ce1' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_7c6204e904068141' AND canonical.source='seed');
UPDATE cards SET suspended=1 WHERE id='s_77648a1ff8b4e8b6' AND source='seed' AND suspended!=1 AND EXISTS(SELECT 1 FROM cards canonical WHERE canonical.id='s_0a860b2903a3f554' AND canonical.source='seed');
UPDATE cards SET front='Query/document embedding compatibility' WHERE id='s_69eb1ea6625ec22c' AND source='seed' AND front!='Query/document embedding compatibility';
