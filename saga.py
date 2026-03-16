class SagaStep:
    def __init__(self,name,execute,compensate):
        self.name=name; self.execute=execute; self.compensate=compensate
class Saga:
    def __init__(self): self.steps=[]; self.log=[]
    def add_step(self,name,execute,compensate):
        self.steps.append(SagaStep(name,execute,compensate)); return self
    def run(self,context):
        completed=[]
        for step in self.steps:
            try:
                step.execute(context); completed.append(step)
                self.log.append(f"OK: {step.name}")
            except Exception as e:
                self.log.append(f"FAIL: {step.name} ({e})")
                for s in reversed(completed):
                    try: s.compensate(context); self.log.append(f"COMPENSATE: {s.name}")
                    except: self.log.append(f"COMPENSATE_FAIL: {s.name}")
                return False
        return True
if __name__=="__main__":
    ctx={'balance':100,'order':None,'shipped':False}
    saga=Saga()
    saga.add_step('charge',lambda c: c.update(balance=c['balance']-50),lambda c: c.update(balance=c['balance']+50))
    saga.add_step('create_order',lambda c: c.update(order='ORD-1'),lambda c: c.update(order=None))
    saga.add_step('ship',lambda c: (_ for _ in ()).throw(Exception("out of stock")),lambda c: None)
    result=saga.run(ctx)
    assert result==False
    assert ctx['balance']==100  # compensated
    assert ctx['order'] is None  # compensated
    print(f"Saga log: {saga.log}")
    print("All tests passed!")
