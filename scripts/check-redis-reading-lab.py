#!/usr/bin/env python3
"""Test beginner Redis commands on disposable localhost Redis 7.2.5 only."""
import argparse, datetime, json, os, shutil, socket, subprocess, tempfile, time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--bin-dir', type=Path, required=True)
args = parser.parse_args()
bin_dir = args.bin_dir.resolve()
server, cli, benchmark = [bin_dir / name for name in ('redis-server', 'redis-cli', 'redis-benchmark')]
results=[]
def record(chapter, check, actual):
    results.append({'chapter':chapter,'check':check,'actual':actual})
def freeport():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));return s.getsockname()[1]
def call(port,*cmd):
    r=subprocess.run([str(cli),'-h','127.0.0.1','-p',str(port),'--raw',*cmd],capture_output=True,text=True,timeout=10)
    if r.returncode:raise RuntimeError((cmd,r.stderr,r.stdout))
    return r.stdout.rstrip('\n')
def config(port,name):return call(port,'CONFIG','GET',name).split('\n')[-1]
def info(port,section):
    return dict(line.split(':',1) for line in call(port,'INFO',section).splitlines() if ':' in line and not line.startswith('#'))
def expect(port,cmd,want,chapter):
    actual=call(port,*cmd)
    assert actual==want,(cmd,want,actual)
    record(chapter,' '.join(cmd),actual)
    return actual
def launch(directory):
    p=freeport()
    log=open(directory/'redis.log','w')
    proc=subprocess.Popen([str(server),'--bind','127.0.0.1','--protected-mode','yes','--port',str(p),'--save','','--appendonly','no','--dir',str(directory),'--dbfilename','dump.rdb'],stdout=log,stderr=subprocess.STDOUT)
    procs.append((proc,log))
    for _ in range(100):
        if proc.poll() is not None:raise RuntimeError((directory/'redis.log').read_text())
        try:
            if call(p,'PING')=='PONG':return p
        except RuntimeError:pass
        time.sleep(.05)
    raise RuntimeError('local server not ready')
procs=[]
with tempfile.TemporaryDirectory(prefix='redis-reading-local-') as tmp:
    try:
        base=Path(tmp);a=base/'a';a.mkdir();p=launch(a)
        expect(p,('SET','study:stock:7','10'),'OK',0)
        expect(p,('GET','study:stock:7'),'10',0)
        expect(p,('DECR','study:stock:7'),'9',0)
        expect(p,('DECR','study:stock:7'),'8',0)
        record(1,'CONFIG GET port (random localhost test port)',config(p,'port'))
        expect(p,('CONFIG','GET','maxmemory'),'maxmemory\n0',1)
        record(1,'maxmemory-policy',config(p,'maxmemory-policy'))
        m=info(p,'memory');record(2,'INFO memory',{key:m.get(key) for key in ('used_memory','used_memory_rss','mem_not_counted_for_evict')})
        expect(p,('SET','study:memory:sample','10'),'OK',2)
        sample_bytes=int(call(p,'MEMORY','USAGE','study:memory:sample'));assert sample_bytes>0
        record(2,'MEMORY USAGE study:memory:sample',sample_bytes)
        expect(p,('MSET','study:p7:name','apple','study:p7:price','1000','study:p7:stock','8'),'OK',3)
        expect(p,('HSET','study:p7','name','apple','price','1000','stock','8'),'3',3)
        expect(p,('TYPE','study:p7'),'hash',3);expect(p,('HGET','study:p7','stock'),'8',3)
        record(3,'Hash encoding and byte comparison',{'encoding':call(p,'OBJECT','ENCODING','study:p7'),'hash_bytes':int(call(p,'MEMORY','USAGE','study:p7')),'strings_bytes':sum(int(call(p,'MEMORY','USAGE',key)) for key in ('study:p7:name','study:p7:price','study:p7:stock'))})
        expect(p,('SET','study:rdb:stock','10'),'OK',4)
        record(4,'BGSAVE',call(p,'BGSAVE'))
        for _ in range(100):
            r=info(p,'persistence')
            if r['rdb_bgsave_in_progress']=='0' and (a/'dump.rdb').exists():break
            time.sleep(.05)
        assert r['rdb_last_bgsave_status']=='ok' and (a/'dump.rdb').exists()
        expect(p,('SET','study:rdb:stock','9'),'OK',4);expect(p,('GET','study:rdb:stock'),'9',4)
        b=base/'b';b.mkdir();shutil.copyfile(a/'dump.rdb',b/'dump.rdb')
        restored=launch(b);expect(restored,('GET','study:rdb:stock'),'10',4)
        record(5,'CONFIG GET appendonly, appendfsync',{'appendonly':config(p,'appendonly'),'appendfsync':config(p,'appendfsync')})
        r=subprocess.run([str(cli),'-p',str(p),'--raw'],input='SET study:order:731 paid\nWAIT 1 100\nGET study:order:731\n',text=True,capture_output=True,timeout=5,check=True)
        assert r.stdout.splitlines()==['OK','0','paid'],r.stdout
        record(8,'same CLI connection: SET, WAIT, GET',r.stdout.splitlines())
        # Title's scenario: ask for two acknowledgments with only one connected replica.
        prdir=base/'wait-primary';prdir.mkdir();primary=launch(prdir)
        rpdir=base/'wait-replica';rpdir.mkdir();replica=launch(rpdir)
        expect(replica,('REPLICAOF','127.0.0.1',str(primary)),'OK',8)
        for _ in range(200):
            if info(replica,'replication').get('master_link_status')=='up':break
            time.sleep(.05)
        else:raise RuntimeError('replica not synchronized')
        r=subprocess.run([str(cli),'-p',str(primary),'--raw'],input='SET study:order:731 paid\nWAIT 2 100\nGET study:order:731\n',text=True,capture_output=True,timeout=5,check=True)
        assert r.stdout.splitlines()==['OK','1','paid'],r.stdout
        record(8,'one connected replica, same CLI connection: SET, WAIT 2 100, GET',r.stdout.splitlines())
        expect(replica,('GET','study:order:731'),'paid',8)

        record(20,'slowlog threshold',config(p,'slowlog-log-slower-than'))
        record(22,'latency threshold',config(p,'latency-monitor-threshold'))
        record(22,'LATENCY LATEST',call(p,'LATENCY','LATEST'))
        expect(p,('SET','study:bench','value'),'OK',23)
        for size in (1,10):
            r=subprocess.run([str(benchmark),'-h','127.0.0.1','-p',str(p),'-n','1000','-c','1','-P',str(size),'-q','GET','study:bench'],capture_output=True,text=True,timeout=20,check=True)
            record(23,'pipeline '+str(size),r.stdout.strip().splitlines()[-1])
        expect(p,('PING',),'PONG',24);expect(p,('ACL','WHOAMI'),'default',24)
        expect(p,('ACL','SETUSER','study_reader','reset','on','nopass','-@all','+get','~study:product:*'),'OK',25)
        expect(p,('ACL','DRYRUN','study_reader','GET','study:product:7'),'OK',25)
        for op,key,extra in [('SET','study:product:7',['x']),('GET','study:order:731',[])]:
            response=call(p,'ACL','DRYRUN','study_reader',op,key,*extra)
            assert 'no permissions' in response,response
            record(25,'ACL DRYRUN '+op+' '+key,response)
        expect(p,('ACL','DELUSER','study_reader'),'1',25)
        expect(p,('XGROUP','CREATE','study:orders','lab','0','MKSTREAM'),'OK',28)
        mid=call(p,'XADD','study:orders','*','order','731')
        record(28,'XADD message id',mid)
        consumed=call(p,'XREADGROUP','GROUP','lab','worker1','COUNT','1','STREAMS','study:orders','>')
        assert mid in consumed and '731' in consumed
        pending=call(p,'XPENDING','study:orders','lab');assert pending.splitlines()[0]=='1',pending
        record(28,'pending before ACK',pending)
        expect(p,('XACK','study:orders','lab',mid),'1',28)
        pending=call(p,'XPENDING','study:orders','lab');assert pending.splitlines()[0]=='0',pending
        record(28,'pending after ACK',pending)
        # Independent saved stream: a clean SHUTDOWN SAVE preserves the group and its PEL.
        streamdir=base/'stream-restart';streamdir.mkdir();stream=launch(streamdir)
        stream_process=procs[-1][0]
        expect(stream,('XGROUP','CREATE','study:restart:orders','lab','0','MKSTREAM'),'OK',28)
        stream_id=call(stream,'XADD','study:restart:orders','*','order','731')
        received=call(stream,'XREADGROUP','GROUP','lab','worker1','COUNT','1','STREAMS','study:restart:orders','>')
        assert stream_id in received and '731' in received
        pending=call(stream,'XPENDING','study:restart:orders','lab')
        assert pending.splitlines()[0]=='1',pending
        call(stream,'SHUTDOWN','SAVE')
        assert stream_process.wait(timeout=5)==0 and (streamdir/'dump.rdb').exists()
        record(28,'clean SHUTDOWN SAVE, RDB exists',True)
        restarted_stream=launch(streamdir)
        pending=call(restarted_stream,'XPENDING','study:restart:orders','lab')
        assert pending.splitlines()[0]=='1' and stream_id in pending,pending
        record(28,'pending after clean restart',pending)
        claim=call(restarted_stream,'XAUTOCLAIM','study:restart:orders','lab','worker2','0','0-0','COUNT','1')
        assert stream_id in claim and '731' in claim,claim
        record(28,'XAUTOCLAIM after clean restart',claim)
        expect(restarted_stream,('XACK','study:restart:orders','lab',stream_id),'1',28)
        assert call(restarted_stream,'XPENDING','study:restart:orders','lab').splitlines()[0]=='0'
        record(28,'pending after recovered worker ACK',0)

        expect(p,('SET','study:loop:stock','10'),'OK',29)
        waiting=subprocess.Popen([str(cli),'-p',str(p),'--raw','BLPOP','study:loop:orders','30'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            for _ in range(100):
                if 'cmd=blpop' in call(p,'CLIENT','LIST'):break
                time.sleep(.05)
            else:raise RuntimeError('did not observe blocked client')
            assert waiting.poll() is None
            expect(p,('GET','study:loop:stock'),'10',29)
            expect(p,('LPUSH','study:loop:orders','731'),'1',29)
            out,_=waiting.communicate(timeout=3)
            assert out.splitlines()==['study:loop:orders','731'],out
            record(29,'blocked A finished after B pushed',out.splitlines())
        finally:
            if waiting.poll() is None:waiting.kill();waiting.wait()
        expect(p,('SET','study:sds:word','입고'),'OK',30)
        expect(p,('STRLEN','study:sds:word'),'6',30)
        expect(p,('APPEND','study:sds:word','완료'),'12',30)
        record(30,'OBJECT ENCODING',call(p,'OBJECT','ENCODING','study:sds:word'))
        report={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version':subprocess.check_output([str(server),'--version'],text=True).strip(),'scope':'Pinned Redis 7.2.5 native local subprocesses, random loopback ports, ephemeral files. Selected new beginner examples. Equivalent CLI commands, not Docker invocation. One-replica WAIT shortfall and clean SHUTDOWN SAVE/PEL restart are tested; network partitions, actual external side effects and long-term performance/durability are not covered. Benchmark values are local observations, not production measurements.','status':'pass','checks':results}
        (root/'learning/redis/reading-lab-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(f"PASS: {len(results)} checks in {len(set(r['chapter'] for r in results))} chapters, including actual RDB recovery and WAIT/Streams/BLPOP/UTF-8.")
    finally:
        for proc,log in reversed(procs):
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=5)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
            log.close()
