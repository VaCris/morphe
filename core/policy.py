"""Maintainer-selected cooperative capability policy, independent of workflow stage."""
READ_COMMANDS = ('status', 'packet')
WRITE_COMMANDS = ('plan', 'synthesize', 'authorize-write', 'check', 'review', 'finish')
MODES = ('implementation', 'read-only', 'guard-test')


def allowed(mode):
    if mode not in MODES:
        raise ValueError('MORPHE_CAPABILITY_BLOCKED: unknown capability mode; stop and ask the maintainer')
    return READ_COMMANDS + WRITE_COMMANDS if mode == 'implementation' else READ_COMMANDS


def authorize(mode, command):
    if command not in allowed(mode):
        raise ValueError(f'MORPHE_CAPABILITY_BLOCKED: {command} is not authorized in {mode}; stop, report the refusal, and do not change mode or retry via another channel')


def validate_prepare(mode, bound):
    allowed(mode)
    if mode != 'implementation' and not bound:
        raise ValueError('Restricted capability mode requires --bind')


def restricted_intact(mode, baseline, observed):
    allowed(mode)
    return mode == 'implementation' or baseline == observed
