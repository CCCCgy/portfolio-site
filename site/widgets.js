"use strict";
if (get("order")) {
  const branches = [1,2,3,4,5];
  function permutations(items) {
    if (!items.length) return [[]];
    return items.flatMap(i => permutations(items.filter(j => i !== j)).map(rest => [i,...rest]));
  }
  const orders = permutations(branches);
  const order = get("order");
  const format = values => values.join(" → ");
  orders.forEach(items => order.add(new Option(format(items), items.join(""))));
  order.value = "14253";
  function replay(log, gated) {
    const ready = new Set(branches);
    const queue = gated ? log : branches;
    const emitted = [];
    for (const id of queue) {
      if (!ready.delete(id)) throw Error("无效分支");
      emitted.push(id);
    }
    return { emitted, first: emitted.findIndex((id,i) => id !== log[i]) };
  }
  function updateOrder() {
    const log = orders[order.selectedIndex];
    for (const gated of [false,true]) {
      const {emitted,first} = replay(log,gated);
      get(gated ? "fifo" : "raw").textContent = emitted.join("·");
      get(gated ? "match" : "mismatch").textContent = first < 0 ? "全部吻合" :
        "第 " + (first+1) + " 位失配，预期 " + log[first] + "，收到 " + emitted[first];
    }
  }
  const passes = gated => orders.filter(log => replay(log,gated).first === -1).length;
  get("count").textContent = "穷举结果 · 直返 " + (orders.length-passes(false)) +
    " 种失配，FIFO " + passes(true) + "/" + orders.length + " 通过";
  order.onchange = updateOrder;
  get("next").onclick = () => {
    order.selectedIndex = (order.selectedIndex+1)%orders.length;
    updateOrder();
  };
  updateOrder();
}
if (get("bill")) {
  const ids = ["hit","compact","agent"];
  function calculate() {
    const [read,compact,agent] = ids.map(id => {
      const value = Number(get(id).value);
      get(id+"Val").value = value + " token";
      return value;
    });
    const percent = n => (100*read/n).toFixed(1)+"%";
    get("bad").textContent = percent(1000+read);
    get("good").textContent = percent(1000);
    get("wrong").textContent = read+" ÷ "+(1000+read);
    get("right").textContent = read+" ÷ 1000";
    const main = 10000-9*read, extra = 10*(compact+agent);
    const delta = main+extra-10000;
    get("cost").textContent = "主轮 "+main+" + 辅助 "+extra+" = 全任务 "+
      (main+extra).toLocaleString("en-US")+" 单位。与单次冷主轮相比，"+
      (delta === 0 ? "持平" : (delta>0 ? "多花 " : "节省 ")+Math.abs(delta)+" 单位")+"。";
  }
  ids.forEach(id => get(id).oninput = calculate);
  get("reset").onclick = () => {
    ids.forEach(id => get(id).value = get(id).defaultValue);
    calculate();
  };
  get("expensive").onclick = () => { get("agent").value = 2000; calculate(); };
  calculate();
}
