import nextra from 'nextra'

const withNextra = nextra({})

// 정적 사이트로 내보낸다. Vercel은 out/ 폴더를 그대로 올린다.
export default withNextra({
  output: 'export',
  images: { unoptimized: true }
})
