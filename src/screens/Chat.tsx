import { Page, PageHeader } from '../components/Page'
import { ChatBubble } from '../components/ChatBubble'
import { useTitle } from '../lib/hooks'

export function ChatScreen() {
  useTitle('Hỏi AI')
  return (
    <Page>
      <PageHeader title="Hỏi AI" sub="Lịch sử được lưu. Bôi đen một đoạn trong câu trả lời để tạo thẻ hoặc bài học." />
      <ChatBubble page />
    </Page>
  )
}
