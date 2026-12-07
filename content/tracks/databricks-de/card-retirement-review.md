# 24 đề gộp/retire — chưa được duyệt hoặc áp dụng

Không xóa source, DB row, ID hoặc SRS history. Cần thiết kế retirement và path/deck trước seed.

| Thẻ đề retire (front/ID) | Canonical giữ (deck/#, front/ID) | Lý do |
|---|---|---|
| dbx-key-facts #4: Serverless compute (`s_403768fa1a515414`) | dbx-platform-workspace #26: Mô hình responsibility của serverless (`s_e8900100c787bde6`) | Cùng định nghĩa serverless management responsibility |
| dbx-key-facts #8: Bảng Delta được lưu vật lý như thế nào? (`s_1222211d1ed917d1`) | dbx-delta-lake #2: Delta transaction log (_delta_log) (`s_97b681163747505f`) | Cùng physical Delta log representation |
| dbx-key-facts #10: Time travel trong Delta (`s_2fd839a7646a0991`) | dbx-delta-lake #7: Time travel bằng version và timestamp (`s_21b5478784a1d60f`)<br>dbx-delta-lake #8: RESTORE TABLE (`s_e847bfe8d27ad7c0`) | Time travel và RESTORE đã có canonical riêng |
| dbx-key-facts #16: MERGE INTO (`s_3147a2a1a9c19d07`) | dbx-delta-lake #19: MERGE INTO — các mệnh đề (`s_de4f26f5ec895976`) | Cùng danh sách MERGE clauses |
| dbx-key-facts #17: Change Data Feed (CDF) (`s_76e45bbfbfb2a29d`) | dbx-delta-lake #22: Change Data Feed — bật và đọc (`s_1ff9e7107491de18`)<br>dbx-delta-lake #23: Cột metadata của CDF (`s_e67509cb3856cf6d`) | CDF bật/đọc/metadata đã có canonical |
| dbx-key-facts #18: COPY INTO (`s_eb05bb1dd9a094e4`) | dbx-ingestion-pipelines #11: COPY INTO — tính idempotent và nguồn (`s_2efbcd59c58dd827`) | Cùng COPY file-load idempotency |
| dbx-key-facts #19: Auto Loader (`s_21e322486235775b`) | dbx-ingestion-pipelines #1: Cú pháp Auto Loader cơ bản trong PySpark (`s_b5099562b233dd83`) | Cùng Auto Loader pattern, gộp điều kiện vào thẻ có code |
| dbx-key-facts #21: Auto Loader schema evolution modes (`s_578c4dfc24ffd9de`) | dbx-ingestion-pipelines #5: cloudFiles.schemaEvolutionMode (`s_ba94eab133a0f6bc`) | Cùng schema evolution modes |
| dbx-key-facts #23: Auto Loader suy luận kiểu cho JSON/CSV (`s_95298e0d40740ed7`) | dbx-ingestion-pipelines #3: cloudFiles.inferColumnTypes (`s_acd60590ecdff168`) | Cùng inferColumnTypes |
| dbx-key-facts #24: trigger(availableNow=True) (`s_16c9c8d7105169bc`) | dbx-ingestion-pipelines #8: Auto Loader với Trigger.AvailableNow (`s_a87f5bf96c1c6d68`) | Cùng AvailableNow behavior |
| dbx-key-facts #27: Streaming table vs materialized view (trong pipeline) (`s_1a6b48cb607acc5f`) | dbx-ingestion-pipelines #15: CREATE STREAMING TABLE ... AS SELECT (`s_6da8f11c0b513abe`)<br>dbx-ingestion-pipelines #16: Materialized view (`s_b12cd319ecf5884f`) | Lặp definitions streaming table/MV |
| dbx-key-facts #28: Expectations trong Lakeflow Declarative Pipelines (`s_e51bde8aa52ce0af`) | dbx-ingestion-pipelines #19: Expectation EXPECT (warn) (`s_77f9089309931d42`)<br>dbx-ingestion-pipelines #20: Expectation ON VIOLATION DROP ROW (`s_18f5d02c3e08c6e1`)<br>dbx-ingestion-pipelines #21: Expectation ON VIOLATION FAIL UPDATE (`s_97c2ee3465299716`) | Lặp ba expectation actions |
| dbx-key-facts #30: Triggered vs continuous pipeline (`s_8433ab87d0a4cd43`) | dbx-ingestion-pipelines #28: Pipeline compute: serverless và chế độ (`s_207e46ec0f8d56c2`) | Cùng triggered/continuous pipeline modes |
| dbx-key-facts #31: APPLY CHANGES / AUTO CDC trong pipeline (`s_4eac1265d0c4dbd7`) | dbx-ingestion-pipelines #24: AUTO CDC INTO (APPLY CHANGES) — tham số chính (`s_3e9858ba96787152`) | Cùng AUTO CDC parameter set |
| dbx-key-facts #32: Lakeflow Jobs (Workflows) — thành phần chính (`s_78870a1260e981d1`) | dbx-jobs-production #1: Job, task và run (`s_d499b1b9fe3f854a`)<br>dbx-jobs-production #2: Task dependencies và DAG (`s_b2f52478d8dd6b44`)<br>dbx-jobs-production #10: Job triggers — schedule, file arrival, table update, continuous (`s_4556496b63d0157c`) | Lặp job/task/DAG/trigger overview |
| dbx-key-facts #33: Repair run (`s_680d13d963019821`) | dbx-jobs-production #8: Repair run (`s_6394941867b664e8`) | Exact front và cùng Repair run behavior |
| dbx-key-facts #34: Task values (`s_34b6b8566dba1aa7`) | dbx-jobs-production #6: Task values (taskValues) (`s_bc02157585dd041d`) | Cùng taskValues set/get |
| dbx-key-facts #35: Databricks Asset Bundles (`s_24db274b902cc2b2`) | dbx-jobs-production #16: Databricks Asset Bundles (DABs) (`s_49613e5d9663d7b9`) | Cùng bundle IaC definition |
| dbx-key-facts #36: Unity Catalog — namespace và metastore (`s_e71d005ec59d6de5`) | dbx-unity-catalog #1: Metastore trong Unity Catalog (`s_382212f08d5fa1e7`)<br>dbx-unity-catalog #3: Ba cấp tên (three-level namespace) (`s_feb05cb0fe285461`) | Lặp metastore/namespace |
| dbx-key-facts #37: Quyền tối thiểu để SELECT một bảng trong Unity Catalog (`s_d07eee89af0cca1d`) | dbx-unity-catalog #4: Quyền USE CATALOG và USE SCHEMA (`s_a0813da5f9fc8cba`)<br>dbx-unity-catalog #5: Kế thừa quyền (privilege inheritance) (`s_4bfd1324ff0c8899`) | Lặp USE prerequisites/inheritance |
| dbx-key-facts #38: Row filter và column mask (`s_339c83a0cdbe3df0`) | dbx-unity-catalog #19: Row filter (`s_9059157431781c0f`)<br>dbx-unity-catalog #20: Column mask (`s_944784242e7748b3`) | Lặp row-filter/mask definitions |
| dbx-key-facts #39: External location, storage credential và volume (`s_895654d58569750a`) | dbx-unity-catalog #10: Storage credential (`s_f3001dd7b4aea0ab`)<br>dbx-unity-catalog #11: External location (`s_b27553fa513f54b9`)<br>dbx-unity-catalog #12: Volume managed vs external (`s_aa2cadf54db5132c`) | Lặp credential/location/volume definitions |
| dbx-key-facts #40: Delta Sharing (`s_d7d4b7b6007905fd`) | dbx-unity-catalog #26: Delta Sharing — provider và recipient (`s_3a23d9d9a940c046`) | Cùng sharing protocol/recipient modes |
| dbx-platform-workspace #21: Open sharing vs Databricks-to-Databricks sharing (`s_962eb92a403860e2`) | dbx-unity-catalog #26: Delta Sharing — provider và recipient (`s_3a23d9d9a940c046`) | Cùng recipient-mode definitions; gộp auth clarification vào canonical |

Nếu duyệt đủ24: active211→187; key-facts40→17 dưới sàn25. Không thêm8 thẻ filler.
Chuyển deck sẽ đổi ID theo schema hiện tại; cần blueprint/ID decision, không tự thực hiện.
Exact front Repair run: giữ jobs-production#8, đề retire key-facts#33; hiện cả hai source vẫn giữ nguyên.
