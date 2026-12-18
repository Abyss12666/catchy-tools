// Compare a fixed roster to a snapshot of receipts at one observation time.
// This checks the bindings the caller supplied. It cannot attest the source.
const text = value => typeof value === 'string' && value.length > 0 && value === value.trim() &&
  value.normalize('NFC') === value && !/[\p{C}\p{Default_Ignorable_Code_Point}]/u.test(value);
const tick = n => Number.isSafeInteger(n) && n >= 0;

export function check(jobs, receipts, at = 19) {
  const invalid = {code:'invalid', rows:[]};
  if (!Array.isArray(jobs) || !jobs.length || !Array.isArray(receipts) || !tick(at)) return invalid;
  const roster = new Map(), ids = new Set(), issues = new Map();
  for (const job of jobs) {
    if (!Array.isArray(job) || job.length !== 3 || !Array.from(job).every(text)) return invalid;
    const [slot,id,root]=job;
    if (roster.has(slot) || ids.has(id)) return invalid;
    ids.add(id);
    roster.set(slot,{id, root, states:new Set(), independent:false});
  }
  function flag(slot,code) {
    if (!issues.has(slot)) issues.set(slot,new Set());
    issues.get(slot).add(code);
  }
  for (const row of receipts) {
    if (!Array.isArray(row) || row.length!==5 || !Array.from(row.slice(0,3)).every(text) ||
        !['ok','failed'].includes(row[3]) || !tick(row[4])) return invalid;
    const [slot,id,root,status,until]=row;
    const task=roster.get(slot);
    if (!task || task.id!==id) { flag(slot,'mismatch'); continue; }
    task.states.add(status);
    task.independent ||= task.root!==root;
    if (until<=at) flag(slot,'expired');
  }
  for (const [slot,t] of roster) {
    if (t.states.size===0) flag(slot,'missing');
    else if (t.states.size>1) flag(slot,'conflict');
    else if (t.states.has('failed')) flag(slot,'failed');
    else if (!t.independent) flag(slot,'echo');
  }
  const rows=[...issues.keys()].sort();
  const order=['mismatch','conflict','failed','expired','echo','missing'];
  const code=order.find(k=>rows.some(i=>issues.get(i).has(k))) || 'ok';
  return {code,rows,issues:rows.map(slot=>[slot,order.filter(k=>issues.get(slot).has(k))])};
}

// Sum a union of half-open intervals. Parallel calls must not double the wall clock.
function duration(spans) {
  let total=0, cursor=0;
  for (const [start,stop] of spans.sort((a,b)=>a[0]-b[0])) {
    total += Math.max(0,stop-Math.max(start,cursor));
    cursor=Math.max(cursor,stop);
  }
  return total;
}
function validate(trace, limit) {
  if (!Array.isArray(trace)) throw new RangeError('invalid timeline');
  for (const span of trace) {
    if (!Array.isArray(span)) throw new RangeError('invalid span');
    const [kind, start, end] = span;
    if (!['tool','wait'].includes(kind) || !tick(start) || !tick(end) || start>end || end>limit) {
      throw new RangeError('invalid span');
    }
  }
}
export function elapsed(trace,until) {
  validate(trace, Number.MAX_SAFE_INTEGER);
  return summarize(trace,until);
}
function summarize(trace,until) {
  if (!tick(until)) throw new RangeError('invalid time');
  const toolSpans=[], waits=[];
  for (const [type,start,end] of trace) {
    if (start<until) (type==='wait'?waits:toolSpans).push([start,Math.min(until,end)]);
  }
  const tools=duration(toolSpans), wait=duration(waits), covered=duration([...toolSpans,...waits]);
  return {total:until,tools,wait,overlap:tools-(covered-wait),unknown:until-covered};
}

// Replay an immutable snapshot. Only expose final receipts once the run ends.
export function report(ticket,trace,now,mode,metrics) {
  if (!tick(now) || !tick(ticket.end) || now>ticket.end || !['all','brief','quiet'].includes(mode)) throw new RangeError('invalid replay');
  validate(trace,ticket.end);
  const time=metrics?summarize(trace,now):null;
  const audit=now!==ticket.end ? null : ticket.receipts===null ? {code:'unknown',rows:[]} : check(ticket.jobs,ticket.receipts,now);
  const active=type=>trace.some(([k,start,end])=>type===k && start<=now && now<end);
  const state=audit?(audit.code==='ok'?'matched':'review'):active('wait')?'approval':active('tool')?'working':'unknown';
  const messages=[];
  if (mode!=='quiet') {
    if (mode==='all') messages.push([0,'start']);
    for (const [kind,start,end,title] of trace) {
      if (start<=now && (mode==='all'||kind==='wait')) messages.push([start,kind,title]);
      if (end<=now && mode==='all') messages.push([end,'end',title]);
    }
    if (audit) messages.push([ticket.end,audit.code]);
    messages.sort((a,b)=>a[0]-b[0]);
  }
  return {state,audit,time,messages};
}

