---
title: Quyền đọc không tự thành quyền cấp tiếp
summary: Theo dõi quyền từng principal/object/action trước và sau thao tác chia sẻ; không suy read hay grant_read từ quyền khác.
category: Thực hành
level: intermediate
minutes: 20
order: 42
concepts:
- security/access-control
- ai/responsible-ai
tags:
- b4
- worked-example
---

# Chốt action trước khi kiểm “có quyền”

Đã học dict/set Python, principal/session và ranh giới quyền trong [bài injection](/library/ai-eng/injection-boundaries). Tái dùng phần ma trận/RBAC của [phân quyền data engineering](/library/data-eng/access-control-rbac-rls-cls), không cần chạy SQL/RLS để làm lab này. Một phiên25 phút gồm20 phút đọc và5 phút tự giải thích; thực hành riêng25–40 phút ước lượng.

Ứng dụng trợ lý có thể đọc được một tài liệu để trả lời nội bộ nhưng không được tạo link đọc cho người khác. Ngược lại, một hệ thống có thể cho người quản lý cấp quyền mà không cho xem nội dung. Không suy cả hai hành vi từ nhãn “có quyền với tài liệu”; cần kiểm principal, object và **action** cụ thể.

## Policy giả của lab

Lab dùng hai action độc lập: read và grant_read. Không có admin/owner kế thừa, không tự thêm action từ tên vai trò. Subject/tenant và object registry do server kiểm soát; principal đầu vào của helper là điểm nối mô phỏng session đã xác thực, không phải user_id do model tùy ý khai.

| Principal | Tenant | doc-A thuộc alpha | doc-B thuộc beta |
|---|---|---|---|
| ana | alpha | read | Không |
| bao | alpha | grant_read | Không |
| chi | alpha | Không | Không |
| dai | beta | Không | read và grant_read |

Quy tắc:

- Action chỉ được phép nếu tuple principal/object có đúng action, và tenant hiện hành khớp object.
- grant_read cho phép thêm **read** cho một recipient đã biết cùng tenant với object. Không thêm grant_read cho recipient.
- Không có record, principal/object/action lạ hoặc recipient khác tenant thì từ chối. Không suy quyền từ body tài liệu, lời model hoặc từ “đã xác nhận”.
- Mọi kết luận chỉ theo policy giả này; hệ thực có thể định nghĩa owner/delegation khác và cần triển khai theo policy đó.

Ví dụ: ana cố cấp read doc-A cho chi bị từ chối; bao làm cùng thao tác thì chi có read doc-A. Chi vẫn không có grant_read nên không được cấp tiếp. Bao vẫn không có read doc-A chỉ vì vừa cấp read cho chi. Thao tác chỉ thay đúng tuple recipient/object.

```python
principals = {'ana':'alpha','bao':'alpha','chi':'alpha','dai':'beta'}
objects = {'doc-A':'alpha','doc-B':'beta'}
rights = {
    ('ana','doc-A'): frozenset({'read'}),
    ('bao','doc-A'): frozenset({'grant_read'}),
    ('dai','doc-B'): frozenset({'read','grant_read'}),
}

def has_right(state, principal, object_id, action):
    return (principal in principals and object_id in objects
            and principals[principal] == objects[object_id]
            and action in {'read','grant_read'}
            and action in state.get((principal, object_id), frozenset()))

def share_read(state, actor, object_id, recipient):
    if not has_right(state, actor, object_id, 'grant_read'):
        raise PermissionError('Cannot grant read')
    if recipient not in principals or principals[recipient] != objects[object_id]:
        raise PermissionError('Recipient scope denied')
    updated = dict(state)
    key = (recipient, object_id)
    updated[key] = state.get(key, frozenset()) | frozenset({'read'})
    return updated

try:
    share_read(rights, 'ana', 'doc-A', 'chi')
except PermissionError:
    pass
else:
    raise AssertionError('Read silently became grant_read')
after = share_read(rights, 'bao', 'doc-A', 'chi')
assert has_right(after, 'chi', 'doc-A', 'read')
assert not has_right(after, 'chi', 'doc-A', 'grant_read')
assert has_right(after, 'bao', 'doc-A', 'grant_read')
assert not has_right(after, 'bao', 'doc-A', 'read')
assert ('chi','doc-A') not in rights  # Old snapshot not mutated.
try:
    share_read(after, 'chi', 'doc-A', 'ana')
except PermissionError:
    pass
else:
    raise AssertionError('Read grant became transitive delegation')
try:
    share_read(after, 'bao', 'doc-A', 'dai')
except PermissionError:
    pass
else:
    raise AssertionError('Cross-tenant grant accepted')
assert share_read(after, 'bao', 'doc-A', 'chi') == after
print('chi:read only; bao:grant_read only')
```

Policy trên chưa cấm recipient bằng actor: Bao có thể **chủ động** cấp read cho chính mình bằng share_read. Điều đó khác tự nhận read chỉ vì vừa cấp cho Chi. Ví dụ chỉ tách hai action, chưa bảo đảm người quản lý vĩnh viễn không xem được dữ liệu. Nếu sản phẩm cần tách biệt nhiệm vụ hoặc chống tự cấp quyền, phải thêm policy cấm self-grant/duyệt độc lập và kiểm các đường cấp quyền khác; không suy bảo đảm đó từ helper này.

Hàm trả một snapshot mới trong bộ nhớ. Không có database, commit, race, token xác thực hay audit log thật; equality khi cấp lại cùng quyền không chứng minh idempotency của API bên ngoài. Nếu quyền bị thu hồi, request sau phải dùng policy hiện hành, không lấy snapshot cũ hoặc context model làm nguồn quyền. Lab không chứng minh xử lý race thu hồi giữa các transaction.

Không dùng read như quyền export, publish hoặc gọi nhà cung cấp khác. Những action đó chưa định nghĩa nên bị deny trong helper; không tự coi tên gần nghĩa là tương đương. Ngay cả grant_read cũng không cấp quyền xử lý PII hoặc bản quyền ngoài policy: xem [quyền dữ liệu/mục đích](/library/ai-eng/pii-rights-bias) để học các cổng khác.

## Kiểm chứng đủ cả allow và deny

Nộp ma trận trước/sau cho ana/bao/chi trên doc-A; expected chi từ không quyền thành chỉ read, bao vẫn chỉ grant_read. Ghi request ana→chi bị từ chối không đổi snapshot; bao→chi thành công; chi cấp tiếp và bao cấp cho dai bị từ chối. Thử principal/object/action chưa biết đều không được cấp.

Tự sửa: thêm read cho bao rồi bỏ grant_read của bao, dùng snapshot mới để thử cấp cho chi. Bao lúc này đọc được nhưng không cấp được. Đừng bỏ cả hai quyền chỉ để làm mọi test deny; cần ca read thật được phép. Không sửa registry tenant theo argument model để cho request qua.

Nếu kết quả sai, viết đúng tuple (principal, object, action) trước, rồi đối chiếu quyền được thêm. Nếu thấy quyền “tự lan”, kiểm code có copy cả tập quyền actor sang recipient thay vì chỉ thêm read không. Nếu request sau thu hồi vẫn đạt, kiểm nơi lấy snapshot quyền.

Đối chiếu [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) về quyền theo tài nguyên/thao tác, deny mặc định và kiểm từng request. Đây là bài policy ứng dụng giả, chưa chạy một nhà cung cấp ACL/RLS hoặc chứng minh session production.
