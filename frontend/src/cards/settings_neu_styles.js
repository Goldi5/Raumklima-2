// Aussehen der neuen Einstellungen. Farben kommen aus dem Home-Assistant-Design (hell und dunkel).
export const NEU_STYLES = `
  ha-card.settings.neu { padding:0; overflow:visible; background:var(--primary-background-color); border:0; box-shadow:none; container-type:inline-size;
    --ln:color-mix(in srgb, var(--primary-text-color) 13%, transparent); --well:color-mix(in srgb, var(--primary-text-color) 7%, transparent);
    --mu:color-mix(in srgb, var(--primary-text-color) 68%, transparent); --box:var(--ha-card-background, var(--card-background-color, #fff));
    --ac:var(--rk-heat); --at:color-mix(in srgb, var(--rk-heat) 62%, var(--primary-text-color)); --wt:color-mix(in srgb, var(--rk-warn) 55%, var(--primary-text-color)); }
  ha-card.neu::before, ha-card.neu::after { display:none !important; }
  .nx { color:var(--primary-text-color); font-size:16px; line-height:1.35; font-variant-numeric:tabular-nums; min-height:420px; }
  .nx h1, .nx h2, .nx p { margin:0; } .nx button { font:inherit; color:inherit; }
  .nx :focus-visible { outline:2px solid var(--ac); outline-offset:2px; }
  .nx > .khint { grid-column:1/-1; margin:0 0 12px; }
  .nside { padding:4px 12px 24px; box-sizing:border-box; } .nmain { padding:4px 12px 28px; box-sizing:border-box; min-width:0; }
  .nhead { display:flex; align-items:center; gap:6px; min-height:60px; } .nhead h1 { flex:1; font-size:22px; font-weight:600; padding-left:4px; }
  .nti { flex:1; min-width:0; } .ntop h1 { font-size:20px; padding:0; } .nti p { color:var(--mu); font-size:14px; } .nti em { font-style:normal; } em.warn, small.warn { color:var(--wt) !important; } em.heat, small.heat { color:var(--at) !important; }
  .nback, .nmenu > summary { width:44px; height:44px; border:0; background:transparent; border-radius:22px; display:grid; place-items:center; cursor:pointer; list-style:none; padding:0; flex:none; }
  .nmenu > summary::-webkit-details-marker { display:none; } .nmenu { position:relative; flex:none; }
  .npop { position:absolute; right:0; top:46px; z-index:20; width:270px; background:var(--box); border:1px solid var(--ln); border-radius:14px; padding:6px; box-shadow:0 10px 30px rgba(0,0,0,.28); }
  .npop button, .npop a { display:flex; align-items:center; gap:12px; width:100%; min-height:44px; padding:0 12px; border:0; border-radius:9px; background:transparent; text-align:left; cursor:pointer; box-sizing:border-box; color:var(--primary-text-color); text-decoration:none; font-size:15px; }
  .npop ha-icon { --mdc-icon-size:20px; color:var(--mu); flex:none; } .npop .bad, .npop .bad ha-icon { color:var(--rk-cold); } .npop hr { border:0; border-top:1px solid var(--ln); margin:6px 4px; }
  .nsearch { display:flex; align-items:center; gap:8px; height:46px; padding:0 14px; border-radius:12px; background:var(--box); border:1px solid var(--ln); margin-bottom:18px; } .nsearch ha-icon { color:var(--mu); --mdc-icon-size:20px; }
  .nx .nsearch input { flex:1; min-width:0; border:0; outline:0; background:transparent; color:inherit; font:inherit; padding:0; margin:0; box-shadow:none; width:auto; } .nsearch:focus-within { border-color:var(--ac); }
  .nhomes { display:flex; gap:4px; padding:4px; margin-bottom:14px; border-radius:12px; background:var(--well); } .nhomes button { flex:1; min-height:44px; border:0; border-radius:9px; background:transparent; cursor:pointer; color:var(--mu); font-weight:500; } .nhomes .on { background:var(--box); color:var(--primary-text-color); }
  .nlist h2 { font-size:17px; font-weight:600; margin:0 4px 10px; } .nlist nav + h2 { margin-top:22px; }
  .nbox { background:var(--box); border-radius:14px; padding:0 16px; box-sizing:border-box; }
  .nitem { display:flex; align-items:center; gap:14px; width:100%; min-height:66px; padding:8px 0; border:0; border-bottom:1px solid var(--ln); background:transparent; text-align:left; cursor:pointer; box-sizing:border-box; }
  .nitem:last-child { border-bottom:0; } .nitem > ha-icon { color:var(--mu); flex:none; --mdc-icon-size:24px; } .nitem .nch { --mdc-icon-size:22px; margin-left:-6px; }
  .ndot { width:10px; height:10px; border-radius:5px; flex:none; } .ntx { flex:1; min-width:0; } .ntx b { display:block; font-weight:500; } .ntx small, .nval small { display:block; font-size:14px; color:var(--mu); margin-top:1px; }
  .nval { text-align:right; flex:none; } .nval b { font-size:18px; font-weight:600; } .nnew b, .nitem.nnew > ha-icon { color:var(--at); } .nnew { min-height:52px; }
  .ntabs { display:flex; gap:24px; overflow-x:auto; border-bottom:1px solid var(--ln); margin:4px 0 20px; scrollbar-width:none; flex-wrap:nowrap; padding:0; }
  .nx .ntabs button { flex:none; border:0; border-radius:0; background:transparent !important; padding:12px 0; min-height:44px; cursor:pointer; color:var(--mu); font-weight:500; font-size:16px; border-bottom:3px solid transparent; white-space:nowrap; box-shadow:none; }
  .nx .ntabs button.on { color:var(--primary-text-color); border-bottom-color:var(--ac); }
  .nx .ntabs button.empty { display:none; }
  .ntopics { margin-bottom:22px; } .nempty { padding:16px 0; color:var(--mu); font-size:15px; } .nsaved { color:var(--mu); font-size:14px; padding:14px 4px 0; }
  .ndemo { background:color-mix(in srgb, var(--rk-air) 16%, var(--box)); border-radius:12px; padding:12px 14px; font-size:14px; margin:0 0 8px; }
  /* Skala */
  .ngrid { display:grid; gap:16px; margin-bottom:22px; grid-template-columns:minmax(0,1fr); } .nlad { padding:16px; margin-bottom:22px; } .nlad .ngrid { margin:0; }
  .nnow { display:flex; align-items:center; gap:10px; color:var(--mu); font-size:15px; margin-bottom:20px; } .nnow i, .nmark { width:22px; height:4px; border-radius:2px; background:var(--primary-text-color); }
  .nscale { position:relative; } .ntick { position:absolute; left:0; font-size:13px; color:var(--mu); } .nbar { position:absolute; left:44px; top:0; width:26px; border-radius:13px; background:var(--well); overflow:hidden; } .nbar i { position:absolute; left:0; right:0; }
  .nmark { position:absolute; left:38px; width:38px; box-shadow:0 0 0 2px var(--box); }
  .nlv { position:absolute; left:84px; right:0; height:48px; display:flex; align-items:center; gap:12px; padding:0 14px; border:0; border-radius:12px; background:transparent; text-align:left; cursor:pointer; } .nlv i { width:12px; height:12px; border-radius:6px; flex:none; } .nlv span { flex:1; } .nlv b { font-weight:600; } .nlv.on { background:var(--well); } .nlv.on span { font-weight:600; }
  .nedit { border-top:1px solid var(--ln); padding-top:18px; } .nset { display:flex; align-items:center; gap:14px; } .nset > div { flex:1; text-align:center; } .nset strong { display:block; font-size:38px; line-height:1.1; font-weight:600; } .nset span { font-weight:500; } .nedit p { text-align:center; color:var(--mu); font-size:15px; margin-top:12px; }
  .nx .nbig { width:60px; height:60px; border:0; border-radius:16px; background:var(--ac); color:#1b1209; display:grid; place-items:center; cursor:pointer; } .nbig ha-icon { --mdc-icon-size:28px; } .nbig:active { transform:scale(.96); }
  /* Woche */
  .nweek { padding:16px; } .naxis { display:flex; justify-content:space-between; margin:0 0 6px 34px; font-size:13px; color:var(--mu); } .nday { display:grid; grid-template-columns:34px minmax(0,1fr); align-items:center; margin-bottom:4px; } .nday > span { font-weight:500; } .nday > div { position:relative; height:44px; border-radius:9px; background:var(--well); overflow:hidden; }
  .nx .nblk { position:absolute; top:0; bottom:0; border:0; border-radius:9px; padding:0; cursor:pointer; font-size:14px; font-weight:600; background:color-mix(in srgb, var(--ac) 45%, var(--box)); color:var(--primary-text-color); overflow:hidden; } .nx .nblk.on { background:var(--ac); color:#1b1209; z-index:1; }
  .nwed { padding:14px 16px; } .ndays { display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap:4px; padding-bottom:12px; } .ndays button { height:44px; border:0; border-radius:10px; background:var(--well); color:var(--mu); font-weight:500; cursor:pointer; padding:0; } .nx .ndays .on { background:var(--ac); color:#1b1209; }
  .nline { display:flex; align-items:center; justify-content:space-between; gap:12px; min-height:60px; border-top:1px solid var(--ln); } .nline .stepper b { min-width:76px; text-align:center; font-weight:600; }
  .nx .nadd, .nx .ndel { display:flex; align-items:center; justify-content:center; gap:8px; width:100%; min-height:48px; border:1px solid var(--ln); border-radius:12px; background:transparent; font-weight:500; cursor:pointer; margin-top:10px; } .nx .ndel { border-color:transparent; color:var(--rk-cold); }
  .wk #rkbody .row:has(.sched), .wk #rkbody .row:has([data-schedalways]), .wk #rkbody .row:has([data-schedsrc]), .wk #rkbody .row:has([data-schedsort]), .wk #rkbody .row:has([data-schedadd]), .wk #rkbody .sched-collapse { display:none; }
  .lad #rkbody .row:has([data-key="comfort_temperature"]), .lad #rkbody .row:has([data-key="setback_short"]), .lad #rkbody .row:has([data-key="setback_long"]), .lad #rkbody .row:has([data-key="frost_temperature"]) { display:none; }
  /* vorhandene Gruppen und Zeilen einheitlich */
  #rkbody .roomhead, #rkbody .roomsub, #rkbody .chgbar { display:none; } #rkbody .groups { margin:0; }
  #rkbody .grp { background:var(--box); border:0; border-radius:14px; padding:14px 16px 6px; margin-bottom:16px; } #rkbody .grp > .gh { margin:0 0 4px; gap:10px; } #rkbody .grp > .gh .ic { display:none; } #rkbody .grp > .gh b { font-size:17px; color:var(--primary-text-color); }
  .nx .row { display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:center; gap:6px 14px; min-height:64px; padding:10px 0; margin:0; border:0; border-top:1px solid var(--ln); border-radius:0; background:transparent !important; box-sizing:border-box; }
  #rkbody .rws > .row:first-child { border-top:0; } .nx .row .l { font-size:16px; } .nx .row .l small { font-size:14px; line-height:1.35; color:var(--mu); margin-top:2px; } .nx .row > :not(.l) { justify-self:end; max-width:100%; }
  .nx .row > .v { max-width:46cqw; white-space:normal; overflow-wrap:break-word; } .nx .row:has(> .v) { grid-template-columns:minmax(0,1fr) fit-content(46%); }
  .nx .row:has(> [data-goto]) { grid-template-columns:minmax(0,1fr) auto auto; } .nx .row > [data-goto] { order:2; min-height:44px; min-width:44px; border:0; background:transparent; color:var(--at); font-weight:500; font-size:16px; padding:0 4px; cursor:pointer; }
  .nx .row:has(> [data-goto]) > .chip, .nx .row:has(> [data-goto]) > .v, .nx .row:has(> [data-goto]) > .chip2 { display:none; }
  .nx .row .lbl { display:inline; } .nx .row .lbl .qm { display:inline-grid; vertical-align:middle; margin-left:6px; }
  .nx .row .lbl .qm.rst, .nx .qm.rst { display:inline-flex; align-items:center; box-sizing:border-box; white-space:nowrap; line-height:1; }
  /* Viele Chips dürfen den Text links nicht auf Wortbreite zusammendrücken */
  .nx .row:has(> .chips) { grid-template-columns:minmax(0,1fr) fit-content(58%); }
  .nx .tgl.on { background:var(--ac) !important; }
  .nx .roomlist > .gh, .nx .roomlist .gh .ic { display:none; } .nx .rtile { border:1px solid var(--ln); background:var(--box); box-shadow:none; }
  .nx .row > .chip { width:auto; justify-self:end; }
  .nx .src { display:none; } .nx .qm { width:24px; height:24px; min-width:24px; opacity:.75; } .nx .qm.rst { width:auto; padding:0 8px; border-radius:12px; opacity:1; color:var(--wt); border-color:currentColor; } .nx .qm.rst::after { content:var(--nchg); margin-left:4px; font-size:12px; }
  .nx .stepper, .nx .row > .stepper { display:flex; align-items:center; width:auto; padding:0; gap:0; border:0; border-radius:12px; background:var(--well); } .nx .stepper button { width:44px; height:44px; border:0; border-radius:12px; background:transparent; color:var(--at); font-size:22px; cursor:pointer; } .nx .stepper span { min-width:66px; text-align:center; font-weight:600; }
  .nx .segs { box-sizing:border-box; max-width:100%; margin:0; display:flex; flex-wrap:wrap; gap:4px; padding:4px; border:0; border-radius:12px; background:var(--well); } .nx .segs button { box-sizing:border-box; display:inline-flex; align-items:center; justify-content:center; min-height:44px; padding:6px 12px; border:0; border-radius:9px; background:transparent; color:var(--mu); font-size:14px; font-weight:500; cursor:pointer; flex:1 0 auto; box-shadow:none; } .nx .segs button.on { background:var(--ac); color:#1b1209; }
  .nx select.sel, .nx .inp, .nx .timebtn { min-height:44px; box-sizing:border-box; border:1px solid color-mix(in srgb, var(--primary-text-color) 32%, transparent); border-radius:10px; background:var(--box); color:var(--primary-text-color); font:inherit; padding:0 12px; max-width:100%; }
  .nx .add { display:inline-flex; align-items:center; justify-content:center; gap:8px; min-height:46px; padding:0 16px; border:1px solid var(--ln); border-radius:12px; background:transparent; font-weight:500; cursor:pointer; color:inherit; } .nx .row:has(> div > .add) .l { display:none; } .nx .row:has(> div > .add) { grid-template-columns:minmax(0,1fr); } .nx .row:has(> div > .add) > div:not(.l) { justify-self:start; }
  .nx #rkbody .btn { box-sizing:border-box; min-height:44px; padding:8px 16px; font-size:15px; border-radius:12px; } .nx .rail { padding:0; margin:4px 0 20px; min-height:0; border-radius:0; background:transparent; } .nx details.more > summary { min-height:48px; display:flex; align-items:center; gap:8px; font-size:16px; font-weight:500; color:var(--primary-text-color); cursor:pointer; } .nx details.more { border-top:1px solid var(--ln); margin:0; }
  .nx .helpbox { font-size:14px; }
  .nx .grp .rws { display:block !important; columns:auto !important; }
  .nnarrow { display:none; }
  @container (max-width: 759px) {
    .nwide { display:none; } .nnarrow { display:inline; } .nx .ntabs:not(.rail) { display:none; }
    .nx[data-page="start"] .nmain, .nx[data-page="page"] .nside, .nx[data-page="topics"] .nside { display:none; }
    .nx[data-page="search"] .nlist, .nx[data-page="search"] .ntop, .nx[data-page="search"] .ntabs, .nx[data-page="search"] .ntopics { display:none; }
    .nx .row:has(> .segs), .nx .row:has(> .selwrap), .nx .row:has(> .chips), .nx .row:has(> .days), .nx .row:has(> .sched) { grid-template-columns:minmax(0,1fr); } .nx .row:has(> .segs) > .segs, .nx .row > .selwrap { justify-self:stretch; }
    .nx .row > select.sel { max-width:48cqw; } .nx .row:has(> .chip) { grid-template-columns:minmax(0,1fr) auto; }
  }
  .nx .row:has(> [data-goto]), .nx .row:has(> .l + .chip2:last-child), .nx .row:has(> .l + .chip:last-child) { display:grid !important; grid-template-columns:minmax(0,1fr) auto !important; }
  .nx .row > .chip2, .nx .row > .chip { width:auto !important; justify-self:end !important; } .nx .row > [data-goto] { width:auto !important; justify-self:end !important; }
  .nx .row > .v:has(.timebtn) { max-width:none; white-space:nowrap; } .nx .row:has(> .v .timebtn) { grid-template-columns:minmax(0,1fr) auto; }
  #rkbody .row:has(> div > button[data-roomtab]), #rkbody .row:has(> button[data-roomtab]) { display:none; }
  @container (min-width: 760px) {
    .nx { display:grid; grid-template-columns:290px minmax(0,1fr); } .nside { border-right:1px solid var(--ln); background:var(--box); border-radius:14px 0 0 14px; padding:8px 12px 24px; } .nside .nbox { padding:0; background:transparent; } .nside .nsearch { background:transparent; }
    /* Das Menü links bleibt beim Scrollen stehen; ist es höher als der Bildschirm, scrollt es für sich */
    .nstick { position:sticky; top:calc(var(--header-height, 56px) + 8px); max-height:calc(100vh - var(--header-height, 56px) - 24px); overflow-y:auto; overscroll-behavior:contain; scrollbar-width:thin; }
    .nsm, .nback, .ntopics { display:none; } .nlist h2 { font-size:14px; font-weight:500; color:var(--mu); margin:0 14px 6px; } .nmain { padding:10px 28px 28px; } .ntop h1 { font-size:26px; }
    .nside .nitem { min-height:46px; border:0; border-radius:12px; padding:4px 14px; margin-bottom:2px; } .nside .nitem small, .nside .nch { display:none; } .nside .nitem small.warn { display:block; font-size:13px; } .nside .nval b { font-size:14px; font-weight:400; color:var(--mu); } .nside .nitem:hover { background:var(--well); } .nside .nitem.on, .nside .nitem.on .nval b, .nside .nitem.on > ha-icon { color:var(--at); } .nside .nitem.on { background:color-mix(in srgb, var(--ac) 16%, transparent); }
    .nx[data-page="start"] .nmain .roomlist { margin-top:4px; }
  }
  @container (min-width: 1000px) { .nx .nlad .ngrid, .nx .ngrid:has(.nweek) { grid-template-columns:minmax(0,1.15fr) minmax(0,1fr); align-items:start; } .nlad .nedit { border-top:0; align-self:center; } }
  @media (prefers-reduced-motion: reduce) { .nx * { transition:none !important; animation:none !important; } }
`;
