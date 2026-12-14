"""Read-only QA-08 to QA-11. Run with Python 3.10+ after installing Playwright and Chromium."""
import json, csv, io, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = 'https://vincebraga.github.io/the-human-equation/'
if '--candidate' in sys.argv:
    ROOT='http://127.0.0.1:8765/the-human-equation/'
SIZES = {'QA-08': (375,812), 'QA-09': (768,1024), 'QA-10': (1440,900)}

def review(events):
    return [e for e in events if e['kind'] in ('failed','pageerror','error','exception','overflow')
            or e.get('status',0)>=400 or (e['kind']=='request' and
            (e['method']!='GET' or not e['url'].startswith(ROOT)))]

def test(browser, folder, case, size, target):
    beta=target!='research'
    width,height=size
    url=ROOT+('' if target=='production' else target+'/')
    name=case+'-'+target
    events=[]
    def log(kind,**data):
        events.append(dict(kind=kind,time=datetime.now(timezone.utc).isoformat(),**data))
    ctx=browser.new_context(viewport=dict(width=width,height=height),
                            record_har_path=folder/(name+'.har'),record_har_content='omit')
    ctx.on('request',lambda r: log('request',url=r.url,method=r.method))
    ctx.on('requestfailed',lambda r: log('failed',url=r.url,reason=r.failure))
    ctx.on('response',lambda r: log('response',url=r.url,status=r.status))
    page=ctx.new_page()
    page.set_default_timeout(12000)
    page.on('pageerror',lambda e:log('pageerror',message=str(e)))
    page.on('console',lambda m:log(m.type,message=m.text,location=m.location))
    def capture(stage):
        dims=page.evaluate('''() => [innerWidth,innerHeight,document.documentElement.scrollWidth]''')
        log('overflow' if dims[2]>width else 'layout',stage=stage,dimensions=dims,title=page.title(),url=page.url)
        if dims[:2]!=[width,height]: raise ValueError('Incorrect viewport')
        page.screenshot(path=folder/f'{name}-{stage}.png',animations='disabled')
    def role(kind,label):
        return page.get_by_role(kind,name=label,exact=True)
    def download(label,filename):
        with page.expect_download() as wait:
            role('button',label).click()
        dest=folder/(name+'-'+filename)
        wait.value.save_as(dest)
        log('download',filename=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
        return dest.read_text(encoding='utf-8-sig')
    def check_title(section):
        expect(page).to_have_title('The Human Equation | Prototype 05.2 | '+section)
        log('title',title=page.title())
    def focus(label):
        control=role('link',label)
        control.focus()
        page.keyboard.press('Tab')
        page.keyboard.press('Shift+Tab')
        expect(control).to_be_focused()
        capture('focus')
        page.keyboard.press('Enter')
    try:
        response=page.goto(url,timeout=30000)
        if not response or not response.ok or page.url!=url: raise ValueError('Unexpected navigation')
        expect(page.get_by_role('heading',level=1).first).to_be_visible()
        capture('entry')
        digest=hashlib.sha256(response.body()).hexdigest()
        log('document',sha256=digest)
        assert digest==hashlib.sha256(Path(target+'/index.html' if beta else 'dashboard/index.html').read_bytes()).hexdigest(), 'Deployed bytes differ from checkout'
        if beta:
            assert '<title>The Human Equation | Prototype 05.2</title>' in response.text()
            check_title('home')
            expect(page.get_by_text('Prototype 05.2 · Guided discovery')).to_be_visible()
            focus('Explore Life')
            check_title('life')
            expect(page.locator('#priorityStatus')).to_contain_text('0 of 3')
            for label in ['Money','Growth','Freedom','Connection']:
                role('button',label).click()
            expect(page.locator('#priorityStatus')).to_contain_text('Three selected')
            role('radio','Family time').press('Space')
            expect(role('radio','Family time')).to_be_checked()
            page.locator('#reflection').fill('QA052 | family & time')
            page.locator('#allocationDetails summary').click()
            budget=page.locator('#budgetStatus')
            expect(budget).to_contain_text('0 of 5')
            plus=role('button','Increase Family time')
            for _ in range(5): plus.click()
            expect(plus).to_be_disabled()
            expect(budget).to_contain_text('5 of 5')
            page.locator('#savePlan').click()
            page.locator('#extra').check()
            for _ in range(2): role('button','Increase Extra work').click()
            expect(budget).to_contain_text('7 of 7')
            page.locator('#extra').click()
            expect(page.locator('#extra')).to_be_checked()
            expect(page.locator('#comparison')).to_contain_text('+2 hours')
            capture('allocation')
            plan=download('Download allocation and reflection','allocation.txt')
            assert 'Extra work: 2 hours' in plan and 'Family time: 5 hours' in plan
            reflection=download('Download reflection','reflection.txt')
            page.locator('#finishDiscovery').click()
            check_title('summary')
            summary=download('Download summary','summary.txt')
            for item in ('Alex','Money, Growth, Freedom','Family time','QA052 | family & time'):
                assert all(item in f for f in (summary,reflection,plan)),item
                expect(page.locator('#discoverySummary')).to_contain_text(item)
            capture('summary')
            page.go_back()
            check_title('life')
            expect(budget).to_contain_text('7 of 7')
            page.go_forward()
            check_title('summary')
            role('link','Return to exploration').click()
            page.locator('#clearPlan').click()
            expect(budget).to_contain_text('0 of 7')
            page.locator('#reset').click()
            expect(page.locator('#priorityStatus')).to_contain_text('0 of 3')
            expect(page.locator('#reflection')).to_have_value('')
            role('link','Explore AI').click()
            check_title('ai')
            role('combobox','Choose an activity').select_option(label='Plan a household budget')
            expect(page.get_by_text('Track expenses manually.')).to_be_visible()
            capture('ai')
            role('link','Explore Science').click()
            check_title('science')
            expect(page.locator('#experiment52')).to_contain_text('57.5%')
            expect(page.locator('#experiment52')).to_contain_text('−0.012')
            status=page.locator('#evidenceStatus')
            expect(status).to_contain_text('52 original observation datasets')
            status.scroll_into_view_if_needed()
            capture('science-index')
            assert status.evaluate('(el) => el.scrollWidth <= el.clientWidth'), 'Archive identifier overflows'
            page.locator('#embeddedOnly').check()
            expect(page.locator('#researchCount')).to_contain_text('52 of 52')
            query='Adaptive minus Human-led utility'
        else:
            role('combobox','All fictional profiles').select_option(label='P0002')
            slider=page.locator('#w_meaning')
            slider.press('End')
            expect(page.locator('#life')).to_contain_text('61.02')
            page.locator('#resetWeights').click()
            expect(page.locator('#life')).to_contain_text('67.438')
            focus('Explore futures')
            role('combobox','Assumed AI effectiveness').select_option(label='130%')
            role('combobox','What would you like to compare?').select_option(label='AI adoption (%)')
            expect(page.get_by_text('Unit: percent',exact=True)).to_be_visible()
            expect(page.locator('#legend')).to_contain_text('48.775')
            capture('futures')
            role('link','Test the fees').click()
            expect(page.locator('#fees')).to_contain_text('57.5%')
            expect(page.locator('#fees')).to_contain_text('0.012')
            page.go_back()
            page.go_forward()
            expect(page.locator('#person')).to_have_value('P0002')
            people=list(csv.reader(io.StringIO(download('Download selected table (CSV)','people.csv'))))
            assert [r[0] for r in people[1:]]==[f'P{i:04}' for i in range(1,1001)]
            assert all(len(r)==30 for r in people)
            assert len(list(csv.reader(io.StringIO(download('Export all research metrics (CSV)','metrics.csv')))))==176
            page.locator('#topic').select_option(label='Relationships')
            expect(page.locator('#count')).to_contain_text('8 of 52')
            page.locator('#topic').select_option(label='All themes')
            query='majority'
        search=role('searchbox','Search experiments')
        search.fill('zzQA052none')
        expect(page.get_by_text('0 of 52 experiments',exact=True)).to_be_visible()
        search.fill(query)
        expect(page.get_by_text('1 of 52 experiments',exact=True)).to_be_visible()
        if beta:
            page.get_by_text('View scientific chart',exact=True).click()
            chart=page.get_by_role('img',name='Adaptive minus Human-led utility',exact=False).first
        else:
            chart=page.get_by_text('Experiment 052 · Microsimulation',exact=True)
        expect(chart).to_be_visible()
        chart.scroll_into_view_if_needed()
        capture('research')
        if beta:
            obs=json.loads(download('Download original observation JSON','observation.json'))
            assert sum(obs['counts'])==3000
            jump=role('link','Experiment 52 →')
            expect(jump).to_have_attribute('href','/the-human-equation/research/#experiment-52')
            jump.click()
            page.wait_for_url(ROOT+'research/#experiment-52')
            expect(page.locator('#experiment-52')).to_be_visible()
            capture('research-link')
            if target=='production':
                page.goto(ROOT+'#experiment-12')
                page.wait_for_url(ROOT+'research/#experiment-12')
                expect(page.locator('#experiment-12')).to_be_visible()
                log('bookmark',url=page.url)
        log('complete')
    except Exception as exc:
        log('exception',message=str(exc))
        try: page.screenshot(path=folder/f'{name}-failure.png',timeout=3000)
        except Exception as shot: log('exception',message=str(shot))
    finally:
        ctx.close()
        (folder/(name+'.json')).write_text(json.dumps(events,indent=2))
    return dict(case=name,url=url,viewport=size,issues=review(events),
                result='INVESTIGATE' if review(events) else 'VISUAL REVIEW REQUIRED')

def main():
    folder=Path(datetime.now(timezone.utc).strftime('evidence-%Y%m%dT%H%M%S%fZ'))
    folder.mkdir()
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for case,size in SIZES.items():
            for target in ['production','beta','research']:
                try: row=test(browser,folder,case,size,target)
                except Exception as e: row=dict(case=case,target=target,result='BLOCKED',reason=str(e))
                results.append(row)
                print(row['case'],row['result'],str(row.get('issues',row.get('reason')))[:1200],flush=True)
                (folder/'summary.json').write_text(json.dumps(dict(root=ROOT,browser=browser.version,results=results),indent=2))
        browser.close()
    print(folder,'Review screenshots for clipping, chart readability and control usability. Inspect HAR and console for QA-11.')
    return int(any(r['result']!='VISUAL REVIEW REQUIRED' for r in results))

if __name__=='__main__':
    raise SystemExit(main())
