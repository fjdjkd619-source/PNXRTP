#!/usr/bin/env python3
"""Parser and positive/negative hold model contracts; no runtime claim."""
import copy
import join_guard as d
import audit as a
def raw(entries=13,complete=12,pending=1,reason='nightly-players-online',detail=None,deadline='off',errors=0):
    return '\n'.join((
        'Статус: '+(reason if detail is None else detail),
        f'Обёртки запросов: {entries}; входов в ядро: {entries}; отложено до входа: 0; COMPLETE+lighting без hold: {complete}; ошибок/отмен: {errors}',
        'Подтверждённые записи DONE в LevelDB (наблюдения, не уникальный итог мира): 4; готовые в памяти: 0',
        f'Незавершённые собственные запросы: {pending}/2; память 40%; TPS 19.25',
        'Ночной диск: used=123 usable=99999 entries=10 ageSec=1 error=null; '+reason,
        'Ночной срок: '+deadline))
def reject(f):
    try:f()
    except AssertionError:return
    raise AssertionError('negative accepted')
def s(at,**kw):
    b=raw(**kw);x=d.status_parse(b);assert x==a.status(b);x['monotonic']=at;return x
first=s(1);last=s(8,complete=13,pending=0)
assert a.holds(first,last,[first,last])=={'statusSamples':2,'seconds':7,'entriesHeld':13,'acceptedDrainObserved':True}
idle=s(1,complete=13,pending=0)
assert not a.holds(idle,last,[idle,last])['acceptedDrainObserved']
reject(lambda:a.holds(first,last,[first,s(3,entries=14),last]))
reject(lambda:a.holds(first,last,[first,s(3,reason='null'),last]))
reject(lambda:a.holds(first,s(4,complete=13,pending=0),[first,s(4,complete=13,pending=0)]))
reject(lambda:a.holds(first,s(8),[first,s(8)]))
reject(lambda:d.status_parse(raw(errors=1)))
reject(lambda:a.status(raw(errors=1)))
reject(lambda:d.status_parse(raw(deadline='active remainingSec=1')))
assert not d.status_parse(raw(detail='native-pressure'))['onlineHold']
assert not d.status_parse(raw(reason='null',detail='nightly-players-online'))['onlineHold']
assert d.list_parse('[INFO] There are 1/2 players online:\n[INFO] R16FixtureA\n')==a.online('[INFO] There are 1/2 players online:\n[INFO] R16FixtureA\n')=={'online':1,'maximum':2,'named':True}
assert d.list_parse('There are 0/2 players online:\n')==a.online('There are 0/2 players online:\n')=={'online':0,'maximum':2,'named':False}
assert d.list_parse('There are 1/2 players online:\nSome other name\n') is None
reject(lambda:a.online('There are 1/2 players online:\nSome other name\n'))
reject(lambda:d.list_parse('There are 1/3 players online:\nR16FixtureA\n'))
print('P121_STAGE793_CONTRACTS_PASS parserAgreement=true nativeCountNotGameplay=true acceptedDrainSeparate=true noNative=true')
