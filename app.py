"""Loopback-only, token-gated BedFlow educational dashboard."""
import csv,io,json,os,secrets,hashlib,time
from pathlib import Path
from flask import Flask,render_template,request,jsonify,session,redirect,url_for,Response
from src.serving import Store

def create_app(root=None,token_override=None):
    root=Path(root or os.environ.get('BEDFLOW_ROOT',Path(__file__).resolve().parent))
    app=Flask(__name__);token_file=root/'.local_token'
    if token_override is None:
        if not token_file.exists():
            descriptor=os.open(token_file,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            with os.fdopen(descriptor,'w') as f:f.write(secrets.token_urlsafe(32))
        local_token=token_file.read_text().strip()
    else:local_token=token_override
    app.secret_key=hashlib.sha256(('bedflow-session:'+local_token).encode()).digest()
    app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Strict',MAX_CONTENT_LENGTH=4096)
    @app.before_request
    def protect():
        if request.host.split(':')[0] not in {'127.0.0.1','localhost'}:return jsonify(error='Local access only.'),403
        if request.path in ['/login','/health'] or request.path.startswith('/static/'):return
        if not session.get('authenticated'):
            if request.path.startswith('/api/'):return jsonify(error='Local session required.'),401
            return redirect(url_for('login'))
    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options']='nosniff';response.headers['Referrer-Policy']='no-referrer'
        response.headers['X-Frame-Options']='DENY'
        if not request.path.startswith('/static/'):response.headers['Cache-Control']='no-store'
        return response
    @app.get('/health')
    def health():return jsonify(status='ok',application='BedFlow',scope='educational local prototype')
    @app.route('/login',methods=['GET','POST'])
    def login():
        error=None
        if request.method=='POST':
            if secrets.compare_digest(request.form.get('token',''),local_token):session.clear();session['authenticated']=True;return redirect('/')
            error='Access token not recognised.'
        return render_template('login.html',error=error)
    @app.post('/logout')
    def logout():session.clear();return redirect('/login')
    @app.get('/')
    def index():return render_template('index.html')
    @app.errorhandler(ValueError)
    def bad_value(e):return jsonify(error=str(e)),400
    @app.errorhandler(FileNotFoundError)
    def no_data(e):return jsonify(error=str(e),status='not_ready'),503
    def store():return Store(root)
    def filters():return request.args.get('start','2018-01-01'),request.args.get('end','2020-04-28'),request.args.get('service','All')
    @app.get('/api/meta')
    def meta():
        st=store();manifest=st.manifest
        peak=st.query("SELECT date,SUM(midnight_census) n FROM daily WHERE date>='2018-01-01' GROUP BY date ORDER BY n DESC,date DESC LIMIT 1")
        return jsonify(run_id=manifest['run_id'],completed_at=manifest['completed_at'],quality=manifest['quality'],provenance=manifest['provenance'],versions=manifest['versions'],services=st.services,default_asof=peak[0]['date'] if peak else '2019-01-01',source='Synthea public synthetic 1K sample',synthetic=True,clinical_use=False)
    @app.get('/api/overview')
    def overview():return jsonify(store().overview(*filters(),int(request.args.get('beds',10))))
    @app.get('/api/worklist')
    def worklist():return jsonify(store().worklist(request.args.get('asof','2019-01-01'),request.args.get('service','All')))
    @app.get('/api/scenario')
    def scenario():return jsonify(store().scenario(*filters(),int(request.args.get('beds',10)),float(request.args.get('delay',0))))
    @app.get('/api/model')
    def model():return jsonify(store().manifest['model_metrics'])
    @app.get('/api/export.csv')
    def export():
        result=store().overview(*filters(),int(request.args.get('beds',10)))
        text=io.StringIO();w=csv.DictWriter(text,fieldnames=['date','admissions','discharges','bed_hours','midnight_census']);w.writeheader();w.writerows(result['daily'])
        return Response(text.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=bedflow_synthetic_daily.csv'})
    return app

if __name__=='__main__':
    app=create_app();app.run(host='127.0.0.1',port=int(os.environ.get('BEDFLOW_PORT',5088)),debug=False,use_reloader=False)
