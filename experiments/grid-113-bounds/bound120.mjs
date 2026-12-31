/* Independent check of the conditional 120-point upper bound. Run with Node.js.
   Keep all reflected boards. Choose four or fewer holes among all 28 edge sites.
   Assume a(13)<=98, so any two adjacent sides have at most 4 holes at 121. */
import assert from 'node:assert/strict';

const M = 2 ** 14;
const bySize = Array.from({length: 15}, () => []);
// pairs[d][a] flags the left endpoints of all pairs exactly d apart in row a.
const pairs = Array.from({length: 14}, () => new Uint16Array(M));
for (let a = 0; a < M; ++a) {
  const points = [];
  for (let x = 0; x < 14; ++x) {
    if (!(a & 2 ** x)) continue;
    for (const start of points) pairs[x - start][a] |= 2 ** start;
    points.push(x);
  }
  bySize[points.length].push(a);
}

function canPack(rows, need) {
  if (need === 0) return true;
  // Try every possible first row among the rows still available.
  for (let j = 0; j + need <= rows.length; ++j) {
    const [i, choices] = rows[j];
    if (need === 1 && choices.length) return true;
    for (const x of choices) {
      const next = [];
      for (let k = j + 1; k < rows.length; ++k) {
        const [r, options] = rows[k];
        const p = pairs[Math.abs(i-r)];
        const keep = options.filter(y => !(p[x] & p[y]));
        if (keep.length) next.push([r, keep]);
      }
      if (next.length >= need-1 && canPack(next, need-1)) return true;
    }
  }
  return false;
}

function test(t, b, holes) {
  const rows = [];
  let sum = 28 - holes;
  for (let i = 1; i <= 12; ++i) {
    const p = pairs[i], q = pairs[13-i];
    for (let k = 14; k >= 0; --k) {
      const choices = [];
      for (const r of bySize[k]) {
        if (!(p[t] & p[r]) && !(q[b] & q[r])) choices.push(r);
      }
      if (choices.length) {
        rows.push([i, choices]);
        sum += k;
        break;
      }
    }
  }
  assert.equal(rows.length, 12);
  if (sum < 121) return 'sum';
  const required = 121 - (sum - 12);
  assert(required > 0);
  rows.sort((a, b) => a[1].length-b[1].length);
  assert(!canPack(rows, required), 'Not excluded: ' + t + ', ' + b);
  return 'joint';
}

const stats = Array.from({length: 5}, () => ({sum: 0, joint: 0}));
function visit(start, holes, t, b, e) {
  const h = holes - e;
  if (e && 3*e + 4*h <= 16 && !(e === 4 && h > 0)) stats[e][test(t,b,holes)]++;
  if (holes === 4) return;
  for (let i = start; i < 28; ++i) {
    const step = (i % 14 === 0 || i % 14 === 13) ? 1 : 0;
    const bit = 2 ** (i % 14);
    visit(i+1, holes+1, i < 14 ? t-bit : t, i < 14 ? b : b-bit, e+step);
  }
}
visit(0, 0, M-1, M-1, 0);
console.table(stats.slice(1).map((r, i) => ({corners: i+1, ...r})));
const count = stats.reduce((a,b) => a+b.sum+b.joint,0);
assert.equal(count, 11207);
console.log(count, 'oriented pairs excluded, given a(13) <= 98.');

