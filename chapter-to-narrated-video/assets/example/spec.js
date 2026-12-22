const SPEC={
path:{t:'fig',fig:'f1',h:700,views:[{cue:'a',box:[0,20,800,220]},{cue:'s1',box:[0,40,420,180],hl:[[30,70,200,110]]},{cue:'s2',box:[190,40,420,180],hl:[[300,70,200,110]]},{cue:'s3',box:[0,20,800,220],hl:[[570,70,200,110]]}]},
code:{t:'listing',kind:'code',title:'迴圈（demo.html）',src:'demo.html',fs:32,lh:66,w:860,lines:['while True:','    led.write("1")','    time.sleep(0.5)','    led.write("0")','    time.sleep(0.5)'],marks:[{cue:'on',r:[[2,3]],n:'亮半秒'},{cue:'off',r:[[4,5]],n:'滅半秒',d:'然後回到第一行'}]},
cmp:{t:'table',title:'兩種計時',y:250,ty:168,rh:130,cols:[[160,'做法'],[620,'好處'],[1200,'代價']],rows:[{cue:'sleep',cells:['sleep','簡單','誤差累積']},{cue:'timer',cells:['計時器','準','多寫幾行']}]},
qa1:{t:'qa',n:1,of:1,q:'燈閃得準不準？',c:'大約準，但誤差會累積。',r:'每一圈除了等待，還多花了寫入的時間。',b:'要準就用絕對時間的計時器。'},
quiz1:{t:'quiz',n:1,of:1,q:'兩個半秒都改成一秒，多久閃一次？',a:[['ans','兩秒閃一次','亮 1 秒 + 滅 1 秒']]}
};
