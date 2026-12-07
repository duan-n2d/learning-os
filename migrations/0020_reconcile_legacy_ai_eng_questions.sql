-- Reconcile two older published questions with their current canonical items.
-- Keep the old rows and exam answers so historical attempts remain readable.
UPDATE questions SET active = 0
WHERE source = 'seed' AND track_id = 'ai-eng' AND id IN (
  's_c1b705873e287cc0', -- memory poisoning -> s_f7f40f53f9d3d3af
  's_88393603a7914a11'  -- MCP lifecycle compatibility -> s_3307b3f9cf01b9c5
);
