// All identifiers are synthetic. Times are seconds from the start of this trace.
export function ticket(kind) {
  const jobs = [['01','A','worker-1'], ['02','B','worker-2']];
  const receipts = [['01','A','reader','ok',30], ['02','B','reader','ok',30]];
  switch (kind) {
    case 'good': break;
    case 'swap': receipts[0][1]='B'; receipts[1][1]='A'; break;
    case 'missing': receipts.pop(); break;
    case 'conflict': receipts.push(['01','A','editor','failed',30]); break;
    case 'echo': receipts[0][2]='worker-1'; break;
    case 'stale': receipts[0][4]=19; break;
    case 'failed': receipts[0][3]='failed'; break;
    default: throw new Error('unknown fixture');
  }
  return {jobs,receipts,end:19};
}

export function timeline(kind) {
  const work = [['tool',8,16,'生成索引'], ['tool',16,18,'写入清单']];
  if (kind==='gap') return work;
  if (kind==='approval') return [['wait',2,8,'等待确认'], ...work];
  if (kind==='parallel') return [['wait',2,8,'等待确认'], ['tool',3,11,'核对副本'], ...work];
  throw new Error('unknown timeline');
}
