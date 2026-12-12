"""Join the 2023 INSEE census to Valence IRIS polygons by geographic code."""
import json
import subprocess
from pathlib import Path

BOUNDARIES = ('https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/'
              'georef-france-iris/exports/geojson?where=com_code%3D%2226362%22')


def fetch(url):
    return json.loads(subprocess.check_output(['curl', '-fsSL', '--retry', '2', url]))


def indicator(ids, dataset, filters):
    result = {}
    for i in range(0, len(ids), 10):
        url = (f'https://api.insee.fr/melodi/data/DS_RP_{dataset}_PRINC_IRIS'
               f'?TIME_PERIOD=2023&SEX=_T&{filters}')
        rows = fetch(url + ''.join('&GEO=IRIS-' + key for key in ids[i:i+10]))
        for row in rows['observations']:
            key = row['dimensions']['GEO'].split('-')[-1]
            if key in result or row['attributes']['OBS_STATUS'] != 'A':
                raise ValueError(f'Unexpected observation for {key}')
            result[key] = row['measures']['OBS_VALUE_NIVEAU']['value']
    if set(result) != set(ids):
        raise ValueError('IRIS coverage mismatch')
    return result


def build():
    areas = fetch(BOUNDARIES)
    ids = [f['properties']['iris_code'][0] for f in areas['features']]
    pop = indicator(ids, 'POPULATION', 'AGE=_T&IMMI=_T&NATIONALITY_TYPE=_T&HAR=_T')
    filters = 'AGE=Y15T64&EDUC=_T&EMPSTA_ENQ='
    active = indicator(ids, 'EMPLOI_LR', filters + '1T2')
    unemployed = indicator(ids, 'EMPLOI_LR', filters + '2')
    for f, key in zip(areas['features'], ids):
        f['properties'] = dict(code=key, name=f['properties']['iris_name'][0],
                               population=pop[key], active=active[key], unemployed=unemployed[key])
    return areas


if __name__ == '__main__':
    Path('census.geojson').write_text(json.dumps(build(), ensure_ascii=False))
