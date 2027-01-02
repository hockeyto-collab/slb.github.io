const crypto = require('node:crypto');
const { get } = require('@vercel/blob');

const HOME = 'https://seniorlifebusiness.vercel.app/education.html#pnu-lecture';
const PATHNAME = 'pnu-lifecare-2027/current.pdf';
const RETRY = new Map();
const WINDOW = 10 * 60 * 1000;
const MAX_FAILURES = 10;
const filename = "부산대_라이프케어_사업기획과AI활용_최학희_수강생용.pdf";

function digest(value) {
  return crypto.createHash('sha256').update(value, 'utf8').digest();
}
function sameCode(value, expected) {
  return typeof value === 'string' && value.length <= 64 &&
    crypto.timingSafeEqual(digest(value), digest(expected));
}
function responseHeaders(res) {
  res.setHeader('Cache-Control','private, no-store, max-age=0');
  res.setHeader('CDN-Cache-Control','no-store');
  res.setHeader('Vercel-CDN-Cache-Control','no-store');
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Referrer-Policy','no-referrer');
  res.setHeader('X-Robots-Tag','noindex, nofollow, noarchive');
}
function page(res, status, message) {
  res.status(status);
  res.setHeader('Content-Type','text/html; charset=utf-8');
  res.setHeader('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
  res.send(`<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>수강생 전용 강의자료 | 시니어라이프비즈니스</title><style>body{margin:0;padding:24px;background:#f1f5f8;color:#18334f;font:16px/1.6 system-ui,sans-serif}main{max-width:440px;margin:6vh auto;background:#fff;padding:30px;border:1px solid #d5e1ea;border-radius:16px}h1{font-size:25px;margin:0 0 8px}p{margin:12px 0}label{display:block;font-weight:700;margin:24px 0 6px}input,button{box-sizing:border-box;width:100%;min-height:48px;border-radius:7px;font:inherit}input{padding:12px;border:1px solid #879fb3}button{margin:12px 0;background:#183b63;color:white;border:0;font-weight:700}button.secondary{background:white;color:#183b63;border:1px solid #183b63;margin-top:0}a{color:#183b63}small{color:#52657b}.notice{color:#9b3224;font-weight:700}</style><main><small>부산대학교 미래시민교육원 · 수강생 전용</small><h1>강의자료 받기</h1><p>라이프케어 사업 기획과 AI 활용</p>${message?'<p class="notice" role="alert">'+message+'</p>':''}<form action="/api/pnu-course-material" method="post"><label for="access-code">수강생 비밀번호</label><input id="access-code" name="code" type="password" autocomplete="off" maxlength="64" required><button name="mode" value="download">비밀번호 확인 후 PDF 다운로드</button><button class="secondary" name="mode" value="open">PDF 열기</button></form><small>PDF를 열 때도 같은 비밀번호가 필요합니다.</small><p><a href="${HOME}">← 교육 페이지로 돌아가기</a></p></main></html>`);
}
module.exports = async function handler(req,res) {
  responseHeaders(res);
  if (!['GET','POST'].includes(req.method)) {
    res.setHeader('Allow','GET, POST');
    return res.status(405).end();
  }
  if (req.method === 'GET') return page(res,401,'');
  const expected=process.env.PNU_STUDENT_ACCESS_CODE;
  if (!expected || !process.env.BLOB_READ_WRITE_TOKEN) return page(res,503,'강의자료를 준비 중입니다. 잠시 후 다시 시도해 주세요.');
  const raw=req.body;
  let body;
  if (typeof raw==='string') {
    if (raw.length>512) return page(res,400,'입력값을 확인해 주세요.');
    body=Object.fromEntries(new URLSearchParams(raw));
  } else if (raw && typeof raw==='object' && !Array.isArray(raw)) {
    body=raw;
  } else {
    return page(res,400,'비밀번호를 입력해 주세요.');
  }
  const now=Date.now();
  for (const [key,item] of RETRY) if (item.until<=now) RETRY.delete(key);
  const ip=String(req.headers['x-vercel-forwarded-for'] || req.headers['x-real-ip'] || req.socket?.remoteAddress || 'unknown').split(',')[0].trim();
  const attempt=RETRY.get(ip);
  if (attempt?.count>=MAX_FAILURES) {res.setHeader('Retry-After','600');return page(res,429,'비밀번호 확인을 여러 번 실패했습니다. 10분 후 다시 시도해 주세요.');}
  const valid=sameCode(body.code,expected);
  if (!valid) {
    if (RETRY.size>=4096 && !attempt) return page(res,429,'잠시 후 다시 시도해 주세요.');
    RETRY.set(ip,{count:(attempt?.count||0)+1,until:attempt?.until||now+WINDOW});
    return page(res,403,'비밀번호를 다시 확인해 주세요.');
  }
  RETRY.delete(ip);
  try {
    const blob=await get(PATHNAME,{access:'private'});
    if (!blob || blob.statusCode!==200 || !blob.stream) return page(res,503,'강의자료를 준비 중입니다. 잠시 후 다시 시도해 주세요.');
    const bytes=Buffer.from(await new Response(blob.stream).arrayBuffer());
    // Reject unexpected or incomplete non-PDF data rather than serve it.
    if (bytes.subarray(0,5).toString()!=='%PDF-') return page(res,503,'강의자료를 준비 중입니다. 잠시 후 다시 시도해 주세요.');
    const disposition=body.mode==='open'?'inline':'attachment';
    res.setHeader('Content-Type','application/pdf');
    res.setHeader('Content-Disposition',disposition+'; filename="PNU_Lifecare_2027.pdf"; filename*=UTF-8\'\''+encodeURIComponent(filename));
    res.setHeader('Content-Length',String(bytes.length));
    return res.status(200).send(bytes);
  } catch {
    return page(res,503,'강의자료를 준비 중입니다. 잠시 후 다시 시도해 주세요.');
  }
};
