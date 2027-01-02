package ru.leshaxarisha.pnxrtp;

/** The native request is already issued by the unchanged scheduler. This gate
 * allows only its next independent bounded read-only LevelDB snapshot. */
final class Stage738ProbePipeline {
    static boolean eligible(boolean spawn,int speed,int memory,int interval,boolean noPlayers,
                            int pending,int cap,boolean probeBusy) {
        return spawn&&speed==4&&memory>=0&&memory<65&&interval==1&&noPlayers
                &&cap==2&&pending==1&&!probeBusy;
    }
}
