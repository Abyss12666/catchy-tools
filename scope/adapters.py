from pathlib import Path
import subprocess as sp, os, sys, json, sqlite3, datetime, configparser, tempfile
from importlib.metadata import version
from cases import root

def sources():
    py=sys.version.split()[0]
    return {
    'INI':[py,'ConfigParser.getboolean','https://docs.python.org/3/library/configparser.html#configparser.ConfigParser.getboolean'],
    'Click':[version('click'),'BoolParamType.convert','https://click.palletsprojects.com/en/stable/parameter-types/#bool'],
    'Django':[version('Django'),'BooleanField(required=False).clean','https://docs.djangoproject.com/en/6.1/ref/forms/fields/#booleanfield'],
    'Git':[sp.check_output(['git','--version'],text=True).strip(),'git config --type=bool','https://git-scm.com/docs/git-config#Documentation/git-config.txt-boolean'],
    'Pydantic':[version('pydantic'),'TypeAdapter(bool).validate_python','https://docs.pydantic.dev/latest/api/standard_library_types/#booleans'],
    'Marshmallow':[version('marshmallow'),'fields.Boolean().deserialize','https://marshmallow.readthedocs.io/en/stable/marshmallow.fields.html#marshmallow.fields.Boolean'],
    'Timedelta':[py,'timedelta(microseconds=x) in microseconds','https://docs.python.org/3/library/datetime.html#datetime.timedelta'],
    'SQLite':[sqlite3.sqlite_version,'SELECT round(?,0)','https://sqlite.org/lang_corefunc.html#round'],
    'Pillow':[version('pillow'),'Image F to I','https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.convert'],
    'Node':[sp.check_output(['node','--version'],text=True).strip(),'Math.round','https://tc39.es/ecma262/#sec-math.round'],
    'DuckDB':[version('duckdb'),'CAST(DOUBLE AS INTEGER)','https://duckdb.org/docs/stable/sql/data_types/numeric.html#rounding']}

def flag(project,x):
    import click, marshmallow, pydantic
    from django.conf import settings
    if not settings.configured:settings.configure(USE_I18N=False)
    from django.forms import BooleanField
    if project=='INI':
        c=configparser.ConfigParser(interpolation=None);c['s']={'x':x}
        try:return c.getboolean('s','x')
        except ValueError:return None
    if project=='Git':
        env={k:v for k,v in os.environ.items() if not k.upper().startswith('GIT_')}
        env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,LC_ALL='C')
        with tempfile.TemporaryDirectory() as tmp:
            env['GIT_CEILING_DIRECTORIES']=str(Path(tmp).parent)
            p=sp.run(['git','-c','scope.flag='+x,'config','--type=bool','--get','scope.flag'],cwd=tmp,env=env,capture_output=True,timeout=10)
        if p.returncode==128 and b'bad boolean' in p.stderr:return None
        p.check_returncode();return {b'true':True,b'false':False}[p.stdout.strip()]
    try:
        if project=='Click':return click.BOOL.convert(x,None,None)
        if project=='Django':return BooleanField(required=False).clean(x)
        if project=='Pydantic':return pydantic.TypeAdapter(bool).validate_python(x)
        if project=='Marshmallow':return marshmallow.fields.Boolean().deserialize(x)
    except (click.BadParameter,pydantic.ValidationError,marshmallow.ValidationError):return None
    raise KeyError(project)

def measure(project,x):
    if isinstance(x,str):return {None:'invalid',True:'on',False:'off'}[flag(project,x)]
    if project=='Timedelta':return datetime.timedelta(microseconds=x)//datetime.timedelta(microseconds=1)
    if project=='SQLite':
        from contextlib import closing
        with closing(sqlite3.connect(':memory:')) as db:return int(db.execute('SELECT round(?,0)',(x,)).fetchone()[0])
    if project=='Node':return int(sp.check_output(['node','-e','console.log(Math.round(Number(process.argv[1])))','--',str(x)],timeout=10))
    if project=='Pillow':
        from PIL import Image
        with Image.new('F',(1,1),float(x)) as image, image.convert('I') as converted:return converted.getpixel((0,0))
    if project=='DuckDB':
        import duckdb
        with duckdb.connect(':memory:') as db:return db.execute('select cast(cast(? as double) as integer)',[x]).fetchone()[0]
    raise KeyError(project)
if __name__=='__main__':print(json.dumps(sources(),indent=2))
