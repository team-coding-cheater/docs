import { Footer, Layout, Navbar } from 'nextra-theme-docs'
import { Head } from 'nextra/components'
import { getPageMap } from 'nextra/page-map'
import 'nextra-theme-docs/style.css'

export const metadata = {
  title: { default: '팀 문서', template: '%s – 팀 문서' }
}

export default async function RootLayout({ children }) {
  return (
    <html lang="ko" dir="ltr" suppressHydrationWarning>
      <Head />
      <body>
        <Layout
          navbar={<Navbar logo={<b>팀 문서</b>} />}
          footer={<Footer>팀 문서</Footer>}
          pageMap={await getPageMap()}
          docsRepositoryBase="https://github.com/team-coding-cheater/docs/edit/develop"
          editLink="이 페이지 수정하기"
          feedback={{ content: null }}
          toc={{ title: '목차', backToTop: '맨 위로' }}
        >
          {children}
        </Layout>
      </body>
    </html>
  )
}
