import { Link } from 'react-router'
import { Page, Row } from '../components/Page'
import { useTitle } from '../lib/hooks'

export function NotFound() {
  useTitle('Không có trang này')
  return (
    <Page>
      <Row m="Lỗi" mClass="m--red">
        <div className="stack measure">
          <h1>Không có trang này</h1>
          <p>Đường dẫn có thể đã cũ hoặc gõ nhầm.</p>
          <p>
            <Link to="/">Về trang Hôm nay</Link>
          </p>
        </div>
      </Row>
    </Page>
  )
}
