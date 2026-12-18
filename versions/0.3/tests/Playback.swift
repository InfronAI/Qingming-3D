// AVFoundation chooses the longest track for display. Inspect chapter
// duration as well as the requested frames on either side of every edit.
@preconcurrency import AVFoundation
import Foundation
import CoreGraphics

struct PrintTest: Decodable {
    let file: String
    let seconds: Int
    let size: [Int]
    let silent: Bool
    let chapters: [Int]
    let points: [Int]
}

struct Result: Encodable {
    let file: String
    let frames: Int
    let samples: [Int]
    let chapters: [Int]
    let tracks: [String]
}

enum Problem: Error { case playback(String), timecode(String, Int), chapter(String) }

@main struct Playback {
    static func main() async throws {
        let plan = try JSONDecoder().decode([PrintTest].self,
            from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
        var results: [Result] = []
        for item in plan {
            let url = URL(fileURLWithPath: item.file)
            let asset = AVURLAsset(url: url, options: [AVURLAssetPreferPreciseDurationAndTimingKey: true])
            let (duration, playable, tracks, languages) = try await asset.load(
                .duration, .isPlayable, .tracks, .availableChapterLocales)
            guard let video = tracks.first(where: { $0.mediaType == .video }),
                  playable, abs(duration.seconds - Double(item.seconds)) < 0.0001,
                  tracks.filter({ $0.mediaType == .audio }).count == (item.silent ? 0 : 1)
            else { throw Problem.playback(item.file) }
            let (size, fps) = try await video.load(.naturalSize, .nominalFrameRate)
            guard fps == 24, [Int(size.width),Int(size.height)] == item.size else {
                throw Problem.playback(item.file)
            }
            var starts: [Int] = []
            for lang in languages {
                let marks = try await asset.loadChapterMetadataGroups(withTitleLocale: lang,
                    containingItemsWithCommonKeys: [])
                starts = marks.map { Int(round($0.timeRange.start.seconds * 24)) + 1 }
                if starts == item.chapters { break }
            }
            print(item.file,duration.seconds,"seconds",Int(fps),"fps. Chapter starts",starts)
            guard starts == item.chapters else { throw Problem.chapter(item.file) }
            let generator = AVAssetImageGenerator(asset: asset)
            generator.requestedTimeToleranceAfter = .zero
            generator.requestedTimeToleranceBefore = .zero
            generator.maximumSize = CGSize(width: 720, height: 360)
            for frame in item.points {
                let t=CMTime(value: CMTimeValue(frame - 1), timescale: 24)
                let pic=try await generator.image(at: t)
                guard abs(pic.actualTime.seconds - t.seconds) < 0.00001,
                      pic.image.width > 0, pic.image.height > 0 else {
                    throw Problem.timecode(item.file, frame)
                }
            }
            print("Opened",item.points.count,"frames at exact presentation times")
            results.append(Result(file:item.file,frames:Int(round(duration.seconds*24)),
                         samples:item.points,chapters:starts,tracks:tracks.map{$0.mediaType.rawValue}))
        }
        let encoder=JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted,.sortedKeys,.withoutEscapingSlashes]
        try encoder.encode(results).write(to: URL(fileURLWithPath: CommandLine.arguments[2]),options: .atomic)
    }
}
