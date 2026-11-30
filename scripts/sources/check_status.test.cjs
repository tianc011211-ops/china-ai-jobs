const test=require('node:test');
const assert=require('node:assert/strict');
const {notFound,matchingDetail,closed}=require('./check_status.cjs');
const url=new URL('https://careers.tencent.com/jobdesc.html?postId=123');
test('HTTP 404, the Tencent 404 redirect and soft 404 pages all retire a job',()=>{
  assert(notFound(404,url,'',[]));
  assert(notFound(200,new URL('/404.html',url),'404 | 腾讯招聘',['没有找到页面']));
  assert(notFound(200,url,'职位详情',['404 Not Found']));
  for (const status of [200,403,429,500,503]) assert.equal(notFound(status,url,'岗位详情',['测试 404 错误处理流程']), '');
  assert.equal(notFound(200,url,'岗位详情',['404',...Array(12).fill('岗位职责')]),'');
});
test('only a detail request for the same job can establish an API 404',()=>{
  const endpoint=new URL('/tencentcareer/api/post/ByPostId?postId=123',url);
  assert(matchingDetail(endpoint,'xhr',null,'123'));
  assert(!matchingDetail(endpoint,'xhr',null,'321'));
  assert(!matchingDetail(new URL('/api/post/ByRelated?postId=123',url),'xhr',null,'123'));
  assert(!matchingDetail(endpoint,'image',null,'123'));
  assert(matchingDetail(new URL('/api/v1/jobs/123',url),'fetch',null,'123'));
  assert(matchingDetail(new URL('/jobs/detail',url),'fetch',{requirementId:123},'123'));
  assert(!matchingDetail(new URL('/api/v1/jobs/123/logo',url),'fetch',null,'123'));
});

test('renders employers’ explicit closure notices without treating other instructions as closure',()=>{
  for (const line of ['该职位已下线，欢迎投递其他职位！','您查看的职位已下架，可查看其他招聘中的职位并投递','岗位已下架','该职位已失效','当前职位无法投递']) assert(closed.test(line));
  assert(!closed.test('负责处理职位已下架时的页面提示'));
});
