-- Original synthetic content, isolated local D1 only. Never load into production.
INSERT INTO tracks(id,kind,name,created_at) VALUES ('ai-eng','tech','AI fixture',1);
INSERT INTO concepts(id,title,aliases,created_at) VALUES ('ai/rag','Retrieval-Augmented Generation','["RAG"]',1),('ai/embeddings','Embeddings','[]',1);
INSERT INTO concept_edges(from_id,to_id,type) VALUES ('ai/rag','ai/embeddings','prerequisite');
INSERT INTO articles(id,track_id,slug,title,body,created_at,updated_at) VALUES ('ai-eng/reading','ai-eng','reading','Evidence manual','## Ground an answer

Retrieve evidence before generating an answer. Compare each assertion against the retrieved passage.',1,1);
INSERT INTO learn_lessons(id,track_id,slug,chapter,title,summary,data,created_at) VALUES ('ai-eng/lab','ai-eng','lab','Basics','Evidence lab','Practice finding evidence.','{"learn":["Ground an answer"],"steps":[{"title":"Read evidence","body":"Compare an answer against the retrieved passage."}],"check":[]}',1);
INSERT INTO chapters(id,track_id,position,title) VALUES ('ai-eng/b1','ai-eng',1,'Basics');
INSERT INTO lessons(id,chapter_id,track_id,position,title,guide) VALUES ('ai-eng/check','ai-eng/b1','ai-eng',1,'Evidence checkpoint','Explain how retrieval grounds the answer.');
INSERT INTO decks(id,track_id,name,created_at) VALUES ('ai-eng/deck','ai-eng','Evidence deck',1);
INSERT INTO cards(id,deck_id,front,back,created_at) VALUES ('card-a','ai-eng/deck','Evidence question','Ground claims in evidence.',1);
INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at) VALUES ('question-a','ai-eng','rag','text','How do we ground an answer?','["evidence"]',1);
INSERT INTO content_concepts(content_type,content_id,concept_id) VALUES ('article','ai-eng/reading','ai/rag'),('learn','ai-eng/lab','ai/rag'),('lesson','ai-eng/check','ai/rag'),('deck','ai-eng/deck','ai/rag'),('question','question-a','ai/rag');
INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES ('card-a',1,0,100,'{}',10);
