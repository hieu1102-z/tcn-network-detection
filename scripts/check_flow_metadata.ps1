param([string]$Root='data/raw/cicids2017',[string]$Output='reports/metadata_check/cicids2017_flow_check.json')
$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @"
using System;
using System.IO;
using System.Linq;
using System.Net;
using System.Globalization;
using System.Collections.Generic;
public class FlowMetadataCheck {
 public static string[] Parse(string line) {
  var a=new List<string>(); var b=new System.Text.StringBuilder(); bool q=false;
  for(int i=0;i<line.Length;i++){char c=line[i]; if(c=='"'){if(q && i+1<line.Length && line[i+1]=='"'){b.Append(c);i++;}else q=!q;}else if(c==','&&!q){a.Add(b.ToString().Trim());b.Clear();}else b.Append(c);}
  if(q)throw new Exception("Unclosed quote: multiline record requires another parser");a.Add(b.ToString().Trim());return a.ToArray();
 }
 public static object Scan(string path) {
  using(var r=new StreamReader(path)) {
   var h=Parse(r.ReadLine()); var ix=new Dictionary<string,int>(); for(int i=0;i<h.Length;i++)ix[h[i]]=i;
   string[] required={"Source IP","Destination IP","Timestamp","Flow Duration","Label"};foreach(var k in required)if(!ix.ContainsKey(k))throw new Exception(path+": missing "+k);
   long emptyRows=0;long rows=0,badWidth=0,badTime=0,badIp=0,badDuration=0,negative=0,back=0,ties=0,eligible32=0;DateTime min=DateTime.MaxValue,max=DateTime.MinValue,prev=DateTime.MinValue;double dmax=0;
   var labels=new Dictionary<string,long>();var dates=new Dictionary<string,long>();var hosts=new Dictionary<string,long>();var hostSeen=new Dictionary<string,int>();var eligibleLabels=new Dictionary<string,long>();var examples=new List<string>();var hours=new Dictionary<string,long>();
   string line;while((line=r.ReadLine())!=null){rows++;var a=Parse(line);if(a.Length!=h.Length){badWidth++;continue;}if(a.All(s=>string.IsNullOrWhiteSpace(s))){emptyRows++;continue;}string label=a[ix["Label"]],host=a[ix["Destination IP"]],ts=a[ix["Timestamp"]];Inc(labels,label);Inc(hosts,host);DateTime dt;
    bool timeOk=DateTime.TryParseExact(ts,new[]{"d/M/yyyy H:mm:ss","d/M/yyyy H:mm","dd/MM/yyyy HH:mm:ss","dd/MM/yyyy HH:mm","dd/MM/yyyy HH:mm:ss.FFFFFFF","dd/MM/yyyy hh:mm:ss tt","dd/MM/yyyy hh:mm tt","yyyy-MM-dd HH:mm:ss.FFFFFFF","yyyy-MM-dd HH:mm:ss"},CultureInfo.InvariantCulture,DateTimeStyles.None,out dt);
    if(!timeOk){badTime++;if(examples.Count<5)examples.Add(ts);}else {if(dt<min)min=dt;if(dt>max)max=dt;if(prev!=DateTime.MinValue){if(dt<prev)back++;if(dt==prev)ties++;}prev=dt;Inc(dates,dt.ToString("yyyy-MM-dd"));Inc(hours,label+"|"+dt.ToString("yyyy-MM-dd HH"));}
    IPAddress ip;bool ipOk=IPAddress.TryParse(a[ix["Source IP"]],out ip)&&IPAddress.TryParse(host,out ip);if(!ipOk)badIp++;
    double duration;bool durOk=double.TryParse(a[ix["Flow Duration"]],NumberStyles.Float,CultureInfo.InvariantCulture,out duration)&&!double.IsNaN(duration)&&!double.IsInfinity(duration);if(!durOk)badDuration++;else{if(duration<0)negative++;if(duration>dmax)dmax=duration;}
    if(timeOk&&ipOk&&durOk&&duration>=0){int n;hostSeen.TryGetValue(host,out n);hostSeen[host]=n+1;if(n>=31){eligible32++;Inc(eligibleLabels,label);}}
   }
   return new {file=Path.GetFileName(path),columns=h.Length,header=h,rows,emptyRows,badWidth,badTime,badIp,badDuration,negativeDuration=negative,durationMax=dmax,timeMin=min.ToString("o"),timeMax=max.ToString("o"),adjacentBackwards=back,adjacentTies=ties,labels,dates,destinationHosts=hosts.Count,topHosts=hosts.OrderByDescending(k=>k.Value).Take(5).ToArray(),badTimeExamples=examples,hostCountUpperBoundWindows32=eligible32,hostCountUpperBoundLabels32=eligibleLabels,labelHourCounts=hours};
  }
 }
 static void Inc(Dictionary<string,long>d,string k){long n;d.TryGetValue(k,out n);d[k]=n+1;}
}
"@
$result=@(Get-ChildItem "$Root/*.csv" | ForEach-Object { [FlowMetadataCheck]::Scan($_.FullName) })
$result | ConvertTo-Json -Depth 10 | Set-Content -Encoding utf8 $Output
$result | Select-Object file,columns,rows,emptyRows,badWidth,badTime,badIp,negativeDuration,timeMin,timeMax,adjacentBackwards,hostCountUpperBoundWindows32 | Format-Table -AutoSize

