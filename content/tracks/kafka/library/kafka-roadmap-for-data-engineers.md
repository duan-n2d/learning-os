---
title: Lộ trình Apache Kafka cho Data Engineer
summary: Học Kafka theo hướng xây dựng pipeline đáng tin cậy, quản lý schema, xử lý stream và tích hợp data lakehouse.
category: Data engineering
level: beginner
minutes: 10
tags: [Kafka, Debezium, CDC, streaming, data lakehouse]
---

# Lộ trình Apache Kafka cho Data Engineer

Apache Kafka không chỉ là một message broker. Với Data Engineer, Kafka là lớp vận chuyển sự kiện giúp kết nối hệ thống nguồn, pipeline xử lý thời gian thực và các đích lưu trữ như data warehouse hoặc data lakehouse.

## Sáu năng lực cần xây dựng

1. **Nền tảng:** hiểu KRaft, topic, partition, key, ordering, consumer group, retention và log compaction.
2. **Ingestion:** dùng Kafka Connect và Debezium để lấy CDC từ PostgreSQL, MySQL hoặc MongoDB; dùng sink connector để ghi xuống warehouse hoặc S3.
3. **Data contracts:** dùng Schema Registry với Avro, Protobuf hoặc JSON Schema; nắm backward, forward và full compatibility.
4. **Stream processing:** dùng ksqlDB khi logic viết gọn bằng SQL trên topic Kafka; dùng Flink hoặc Spark Structured Streaming khi windowing, watermarking, late data, join và state phức tạp hơn.
5. **Reliability:** thiết kế retry, dead-letter queue, idempotency và exactly-once phù hợp với từng pipeline.
6. **Vận hành:** theo dõi consumer lag, throughput, error rate và end-to-end latency; bắt đầu local với Docker Compose rồi chuyển sang managed Kafka khi cần.

## Dự án thực hành

Dựng một pipeline `PostgreSQL orders → Debezium → Kafka → Flink/ksqlDB → S3 Parquet`. Schema Registry đứng bên cạnh luồng này: các client hỏi nó để đăng ký hoặc lấy schema, dữ liệu không chảy qua nó. Pipeline cần bắt sự kiện INSERT/UPDATE, kiểm soát schema, tính tổng doanh thu theo tumbling window 5 phút và cho phép query kết quả bằng DuckDB hoặc Athena.

Khi viết portfolio, hãy ghi rõ dữ liệu được đảm bảo đến mức nào, cách xử lý duplicate và poison message, cách replay, cũng như giới hạn của thiết kế. Với Data Engineer, data reliability, schema evolution và khả năng tích hợp quan trọng hơn việc tối ưu sâu broker — phần thường thuộc về SRE hoặc platform engineer.
